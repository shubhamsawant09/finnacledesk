"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State that flows through the agent's graph."""
    conversation: list[types.Content]
    reply: str
    ai_calls: int
    steps: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Define the model step (AI decides what to do)
    async def model_step(state: AgentState) -> AgentState:
        """Call the model with the current conversation and tools."""
        result = await call_model(state["conversation"], tools)
        
        # Update state with AI call results
        state["ai_calls"] += 1
        state["steps"].append(ai_step(state["ai_calls"], result))
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Append Gemini's reply to conversation (unchanged, as Gemini needs it)
        state["conversation"].append(result["content"])
        
        # If the model gave a text answer, store it
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    # Define the tool step (execute requested tools)
    async def tool_step_impl(state: AgentState) -> AgentState:
        """Execute all tool calls requested by the model."""
        # Get the last message (model's reply with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                seconds = time.time() - start
                calls_and_results.append((call, result))
                state["steps"].append(tool_step(call.name, result, seconds))
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                seconds = time.time() - start
                calls_and_results.append((call, e))
                state["steps"].append(tool_step(call.name, e, seconds))
                state["tool_results"].append({"name": call.name, "data": {"error": str(e)}})
        
        # Add tool results to conversation for the model's next turn
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    # Define routing: where should we go after the model step?
    def should_continue(state: AgentState) -> str:
        """Decide whether to call tools or end."""
        # Check if we've hit the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the model requested any tools
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_impl)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "ai_calls": 0,
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": []
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"]
    }

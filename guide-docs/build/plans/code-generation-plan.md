# Code Generation Plan - Module 3b

## guard.py

- [x] Import `re` for regex matching
- [x] Write `refusal_for(text, asker_id)`:
  - [x] Use regex pattern `r'[Ee]\d+'` to find all staff IDs in the text (case-insensitive E followed by digits)
  - [x] Normalize the asker_id to uppercase for comparison
  - [x] Check each found ID: if any differs from asker_id (case-insensitive), return refusal dict
  - [x] Return `{"title": "Access denied", "reason": "You can only view your own expense claims."}` or similar clear message
  - [x] If no problematic IDs found, return None

## agent.py

- [x] Import required modules: `typing` (TypedDict, Annotated), `langgraph` (StateGraph, END), `time`, and from `google.genai` import `types`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` TypedDict with fields:
  - [x] `conversation`: list of types.Content (the Gemini message history)
  - [x] `reply`: str (the final answer text)
  - [x] `ai_calls`: int (count of AI calls made)
  - [x] `steps`: list of dicts (the "What I did" records)
  - [x] `input_tokens`, `output_tokens`, `total_tokens`: int (accumulated across calls)
  - [x] `tool_results`: list of dicts with name and data

- [x] Write `model_step(state: AgentState) -> AgentState`:
  - [x] Get tools and conversation from state
  - [x] Call `await call_model(conversation, tools)`
  - [x] Increment `ai_calls` by 1
  - [x] Append `ai_step(ai_calls, result)` to `steps`
  - [x] Accumulate tokens from result into input_tokens, output_tokens, total_tokens
  - [x] Append result["content"] to conversation (Gemini's reply, unchanged)
  - [x] If result["text"] is not empty, set reply to it
  - [x] Return updated state

- [x] Write `tool_step(state: AgentState) -> AgentState`:
  - [x] Get the last message in conversation (the model's reply with tool calls)
  - [x] Extract tool_calls from that message's parts
  - [x] For each tool call:
    - [x] Record start time
    - [x] Call `await call_tool(session, call.name, call.args, asker_id)` (catch exceptions)
    - [x] Record elapsed time
    - [x] Append result or exception to calls_and_results list
    - [x] Append `tool_step(call.name, result, seconds)` to steps
    - [x] Append `{"name": call.name, "data": result}` to tool_results (or error info)
  - [x] Append `tool_reply(calls_and_results)` to conversation
  - [x] Return updated state

- [x] Write `should_continue(state: AgentState) -> str`:
  - [x] Get the last conversation message (model's reply)
  - [x] Check if any part has a function_call
  - [x] If ai_calls >= MAX_AI_CALLS, return END
  - [x] If no tool calls, return END
  - [x] Otherwise return "tools" (the name of the tool_step node)

- [x] Write `answer(session, text, asker_id)` function:
  - [x] Get tools with `await list_tools(session)`
  - [x] Build initial state: conversation with user's message, empty reply, ai_calls=0, etc.
  - [x] Create StateGraph with AgentState
  - [x] Add "model" node with model_step
  - [x] Add "tools" node with tool_step
  - [x] Set "model" as entry point
  - [x] Add conditional edge from "model" using should_continue
  - [x] Add edge from "tools" back to "model"
  - [x] Compile the graph
  - [x] Invoke graph with initial state
  - [x] Extract and return the final state fields: reply, steps, ai_calls, tokens, tool_results

Note: The tool_step needs access to `session` and `asker_id` from the outer scope. These will be captured in the closure when the step functions are defined inside `answer()`.

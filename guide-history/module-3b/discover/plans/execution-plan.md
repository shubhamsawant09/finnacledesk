# Execution Plan - Module 3b: Guard and Agent

## Files to change

### 1. `guard.py`
Fill the `refusal_for(text, asker_id)` function. Use a regex to find all staff ID patterns (E followed by digits, case-insensitive). If any found ID differs from the asker's ID, return `{"title": "...", "reason": "..."}`. Otherwise return None.

### 2. `agent.py`
Fill the `answer(session, text, asker_id)` function. Build a LangGraph StateGraph with:
- A TypedDict state: conversation, reply, ai_calls, steps, input_tokens, output_tokens, total_tokens, tool_results
- A model_step node: calls `call_model()`, appends the AI step, accumulates tokens, increments ai_calls, appends Gemini's Content to conversation
- A tool_step node: calls each requested tool with `call_tool()`, appends tool steps, collects tool results, appends tool_reply() to conversation
- A routing edge: after model_step, go to tool_step if the model requested tools AND ai_calls < MAX_AI_CALLS, else END

The graph compiles and runs once with the user's message as the starting conversation.

## Tests to verify

- `tests/test_module3b.py` (locked, don't change): all tests pass
- `uv run ask.py` with different messages and employee IDs
- `uv run check.py` for code quality

## What will NOT be done

- Conversation memory across messages (each message is independent)
- Asking the user questions when data is missing
- A YAML allow-list for which tools the agent can use
- Retrying failed tool calls
- Streaming the agent's output

These features are in the full production build that the facilitator demonstrates, but are out of scope for this module.

## Implementation order

1. **Guard first:** Simple regex matching, quick to test in isolation
2. **Agent state and steps:** Define the TypedDict and implement the two step functions
3. **Agent routing:** Add the conditional edge logic
4. **Agent graph:** Compile and invoke the graph, return the final state

This order lets me test the guard independently, then build the agent piece by piece, testing each step's logic before wiring them together.

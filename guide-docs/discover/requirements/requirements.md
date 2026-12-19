# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that lets the model decide which tools to call in a loop, while enforcing two guardrails in code: refuse questions about other employees' data before any AI call, and stop after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The guard must scan the incoming message text for staff ID patterns (like E012 or e012, case-insensitive). If the message names any staff ID that differs from the asker's own ID, the guard returns a refusal dict with a title and reason. If the message names no staff ID, or only the asker's own, the guard returns None and the message proceeds to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Agent runs a model-tool loop
The agent uses LangGraph StateGraph with three parts: a model step that calls Gemini and may request tools, a tool step that calls each requested MCP tool, and a routing edge that sends the flow back to the model after tools, or ends when the model gives a text answer or the limit is reached.

**Test:** A message that needs one tool call produces steps ["ai", "tool", "ai"] and makes 2 AI calls total (one to request the tool, one to answer after the result).

### FR3: State changes only in steps
LangGraph ignores state changes made in edges. The model step and tool step must update state fields (conversation, reply, steps, ai_calls, tokens, tool_results) inside the nodes. The edge only decides where to go next.

**Test:** `result["reply"]` is not empty when the agent answers. If it were changed in an edge, LangGraph would ignore it and return empty.

### FR4: Agent stops after 4 AI calls
If the model keeps requesting tools, the agent must stop after the 4th AI call, even if the model hasn't given a final text answer. The reply field becomes "" and the handler substitutes a fallback message.

**Test:** A fake model that always requests tools is stopped after 4 calls. `result["ai_calls"] == 4` and `result["reply"] == ""`.

### FR5: Steps appear in execution order
The returned steps list must show each AI call and each tool call in the order they happened: model step, tool step, model step, tool step, etc.

**Test:** `[s["kind"] for s in result["steps"]]` matches `["ai", "tool", "ai"]` for a one-tool-call message.

### FR6: Token counts accumulate
The agent sums input_tokens, output_tokens and total_tokens from all AI calls and returns them in the result.

**Test:** Two AI calls with 100 input + 20 output each return `input_tokens=200, output_tokens=40, total_tokens=240`.

### FR7: Tool results are collected
Each tool call's name and returned data go into a tool_results list. If a tool fails, the error is passed back to the model in the function_response, and the tool_step records it as "failed".

**Test:** `result["tool_results"]` includes `{"name": "get_my_expense_claims", "data": [{"claim_id": "EXP-0033", ...}]}`.

## Guardrails (enforced in code)

### G1: Other employees' data never reaches the model
The guard runs before the agent. If a message names another employee's ID, it is refused immediately with no AI call and no tool call. This guardrail is code, not a prompt, because prompts can be talked around.

**How enforced:** `handler.py` calls `guard.refusal_for()` first. If it returns a refusal, the handler returns a refusal response without calling the agent. The test checks that `model.calls == 0` for a refused message.

### G2: Runaway loops are impossible
The agent stops after 4 AI calls, even if the model still wants tools. This prevents a confused model from looping and spending money.

**How enforced:** The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and ends if true. The test uses a fake model that requests tools 100 times and confirms it stops at 4.

## Testing Strategy

- **Unit tests:** `tests/test_module3b.py` checks the guard with various ID patterns, checks the agent's loop with a fake model, and verifies token accumulation and step order.
- **Integration tests:** The test sends two messages in a row through the chat page's POST route to confirm each message gets its own MCP connection.
- **Manual tests:** The success criteria run `ask.py` with different messages and confirm the output mentions the right data or refuses correctly.

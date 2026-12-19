# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking if a message names a staff ID, should the guard match only the exact pattern `E` followed by digits (E012, e017), or should it also catch variations like "employee 012" or "staff E-012"?

**Options:**
A. Match only E followed by digits, case-insensitive (E012, e012)  
B. Also match "employee NNN" and "E-NNN" patterns  
C. Use a strict regex that requires E plus exactly 3 digits  
D. Other (please describe)

**Recommended:** A - The tests show E012 and e012, suggesting simple case-insensitive matching of the E+digits pattern. This keeps the guard focused and fast.

[Answer]: A

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E015's"), should the guard refuse if ANY mentioned ID differs from the asker's, or only if ALL IDs differ?

**Options:**
A. Refuse if any mentioned ID is not the asker's own  
B. Refuse only if all mentioned IDs differ from the asker's  
C. Allow if at least one ID matches the asker's  
D. Other (please describe)

**Recommended:** A - The guardrail is about protecting other employees' data, so any mention of another person's ID should trigger refusal. This is the safest approach.

[Answer]: A

---

## Question 3: LangGraph state structure
What fields should the agent's state TypedDict include beyond conversation (the Gemini messages)?

**Options:**
A. Just conversation; compute everything else on the fly in steps  
B. Add reply, ai_calls, steps, tokens, tool_results for accumulation  
C. Add a "stop_reason" field to track why the agent ended  
D. Other (please describe)

**Recommended:** B - The agent must return reply, ai_calls, steps, tokens, and tool_results. Keeping them in state makes it easy to accumulate across the loop.

[Answer]: B

---

## Question 4: When the agent hits the 4-call limit
If the model wants a 5th AI call (still requesting tools after the 4th), should the agent return an empty reply, or return whatever partial text the model gave in earlier calls?

**Options:**
A. Return empty string "" as the reply  
B. Return any text from the model's last response before stopping  
C. Return a default message like "Query too complex"  
D. Other (please describe)

**Recommended:** A - The test expects `reply` to be "" when stopped at the limit. The handler will substitute "I couldn't answer that here. Please contact the Finance team."

[Answer]: A

---

## Question 5: Tool call error handling
If a tool call fails (e.g., the MCP server returns an error), should the agent pass that error back to the model so it can respond, or should it stop immediately?

**Options:**
A. Pass the error to the model in a function_response with error field  
B. Stop the agent and return the error in the steps  
C. Retry the tool call once before passing the error  
D. Other (please describe)

**Recommended:** A - `model_tools.py` already has `tool_step()` that handles errors, and `tool_reply()` accepts Exception objects. Let the model see the error and decide how to respond.

[Answer]: A

---

## Question 6: Routing decision
The edge after the model step must decide: go to tool step, or end. Should it end if (a) no tool calls AND ai_calls < 4, or (b) no tool calls OR ai_calls >= 4?

**Options:**
A. End if no tool calls AND fewer than 4 calls made (would loop forever)  
B. End if no tool calls OR 4 or more calls made (correct logic)  
C. End only when ai_calls >= 4, regardless of tool calls  
D. Other (please describe)

**Recommended:** B - End if the model gave a text answer (no tool calls) OR if we've hit the limit. Otherwise go to the tool step.

[Answer]: B

---

## Assumptions

1. The staff ID pattern is case-insensitive: E012, e012, E012 all match.
2. The guard refuses as soon as it finds any staff ID that's not the asker's.
3. The agent uses `model_tools.list_tools(session)` to get the tool list once at the start.
4. The agent keeps the conversation as a list of `types.Content` objects, as Gemini expects.
5. The LangGraph graph compiles with `checkpointer=None` (no memory across messages).
6. The state fields match what `handler.py` expects in the return: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results.

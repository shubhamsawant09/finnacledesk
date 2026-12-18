# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send a question to Google's Gemini AI model and return the answer with accurate token usage data. The function must handle transient failures by retrying, ensuring FinnacleDesk answers reliably even when the AI service is temporarily unavailable.

## Functional Requirements

### FR1: Call Gemini API correctly
The function must create a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined as "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** The test `test_it_sends_the_question_and_the_instruction` verifies the function passes the correct model, message text, and system instruction to Gemini.

### FR2: Return accurate token counts
The function must read three token counts from the response's `usage_metadata` attribute:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

These numbers come directly from Gemini's billing system and must never be estimated or invented. LangSmith uses them to calculate the cost of each call.

**Test:** The test `test_it_returns_the_real_token_counts` verifies the function returns the exact counts from the response (12, 5, 17 in the fake client).

### FR3: Return the response text and timing
The function must return a dict with three fields:
- `reply`: the text of Gemini's answer (empty string `""` if the response has no text)
- `usage_metadata`: a dict with the three token counts from FR2
- `duration`: how many seconds the call took, measured as a float

The duration includes all retry attempts and their wait times, showing the user's total wait time.

**Test:** The test `test_it_returns_the_answer` checks for the reply text. The test `test_it_reports_how_long_the_call_took` checks the duration is a number >= 0.

### FR4: Retry transient failures
If the API call fails (network timeout, rate limit 503, server error 500, etc.), the function must retry with exponentially increasing waits: 1 second, then 2 seconds, then up to 4 seconds. After 3 attempts total, if all fail, raise `GeminiAPIError` with a short error message.

The retry logic uses tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - maximum 3 tries
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts

**Test:** The test `test_a_failure_is_retried` verifies that one failure is followed by a successful retry. The test `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts happen before raising `GeminiAPIError`.

## Guardrails

### G1: API key security
The API key must only be read from the environment variable `GEMINI_API_KEY` (already loaded from `.env` by `load_dotenv()`). The key must never be printed to logs, written to files, or included in error messages.

**How enforced:** The function uses `os.getenv("GEMINI_API_KEY")` and passes it directly to the client constructor. No logging statements include the key. The final check at Finish stage runs a grep pattern on staged files to detect any leaked keys.

### G2: Preserve LangSmith tracing
The `@traceable` decorator line above `call_gemini()` must remain unchanged. It automatically sends each call's details to LangSmith for observability. The decorator reads token counts from the returned dict's `usage_metadata` field.

**How enforced:** The existing `@traceable` line is marked as "given" and must not be modified. The function's return dict structure matches what LangSmith expects.

### G3: Don't modify locked files
The test file `tests/test_module1.py` is locked and must not change. All other given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) must remain unchanged.

**How enforced:** Code review before commit. Only `gemini_client.py` is modified (specifically, only the body of `call_gemini()`).

## Testing Strategy

**Unit tests:** Run `uv run pytest tests/test_module1.py` to verify all requirements using a fake Gemini client (no API key needed).

**Integration test via CLI:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with the real Gemini API, verifying the response has a reply and token counts > 0.

**Integration test via endpoint:** Run `uv run check.py` which includes a test of `POST /api/chat` to verify the full handler → gemini_client → response flow.

**Key safety check:** Before commit, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files to detect any leaked API keys (should find nothing).

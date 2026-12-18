# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Fill the body of the `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`).

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` exception class
- The `@traceable` decorator line above the function
- The function signature and docstring

**Implementation approach:**
1. Create an inner function `_do_call()` that makes the actual API call
2. Decorate `_do_call()` with `@retry` from tenacity for automatic retries
3. Measure the total duration (including retries) using `time.time()` before and after
4. Inside `_do_call()`: create the client, call `generate_content()`, catch any exceptions
5. After the call succeeds, extract the reply text and token counts from the response
6. Return a dict with `reply`, `usage_metadata`, and `duration`
7. If all retries fail, tenacity raises the last exception; we catch it and raise `GeminiAPIError`

## Tests to Run

### Unit tests (fake Gemini, no API key needed)
```bash
uv run pytest tests/test_module1.py
```
Expected: All tests pass except the `@pytest.mark.live` test (which is skipped by default).

### CLI integration test (real Gemini, requires API key)
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```
Expected: JSON response with a `reply` string and `usage` object showing `input_tokens`, `output_tokens`, `total_tokens` all > 0.

### Full system check (includes endpoint test)
```bash
uv run check.py
```
Expected: All 7 checks PASS, including the "POST /api/chat returns reply, steps, usage" check.

## What We Will Not Do

1. **Not changing the retry strategy parameters:** The module specifies `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. These are fixed requirements.

2. **Not adding conversation history:** Module 1 handles single messages only. The `handler.py` has a `history` field in the message dict, but it's unused until Module 3. We won't pass history to Gemini yet.

3. **Not adding image support:** The `handler.py` already rejects images. Module 1 is text-only.

4. **Not creating additional test files:** The existing tests in `test_module1.py` are sufficient. We won't add extra tests unless we find a gap during implementation.

5. **Not modifying any other files:** The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, locked test file) stay exactly as they are. Only `gemini_client.py` changes.

## Implementation Order

This is a single unit of work (one function body), so the order is:

1. Write the implementation in `gemini_client.py`
2. Run unit tests (`pytest`)
3. Run CLI test (`ask.py`)
4. Run full check (`check.py`)
5. Fix any issues found
6. Verify all three test commands pass

Total estimated scope: approximately 30-40 lines of code in one function.

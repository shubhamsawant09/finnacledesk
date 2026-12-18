# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini call fails (network error, rate limit, etc.), which exceptions should trigger a retry?

**Options:**
- A. Only catch `RuntimeError` exceptions (as shown in the test)
- B. Catch all exceptions from the Gemini API (`Exception`)
- C. Catch specific Gemini SDK exceptions plus common network errors
- D. Other (please describe)

**Recommended:** B - Catch all exceptions to handle any transient failure (network issues, timeouts, rate limits, server errors). The tenacity decorator will retry any exception, and after 3 attempts we raise `GeminiAPIError`.

**Why:** Network calls can fail in many ways. We want reliability, so we retry any failure and only give up after 3 attempts.

[Answer]: B

---

## Question 2: Empty response handling
If Gemini returns a response object but `response.text` is empty or missing, what should we do?

**Options:**
- A. Return an empty string `""` for the reply field
- B. Raise `GeminiAPIError` to trigger retry
- C. Return a default message like "No response"
- D. Other (please describe)

**Recommended:** A - Return an empty string. The docstring says `"" if there is none`, and an empty reply isn't necessarily an error worth retrying.

**Why:** The tests expect a reply field, and empty content is a valid response (even if unusual). Handler.py will display whatever we return.

[Answer]: A

---

## Question 3: Response duration measurement
Where should we measure the duration: around just the API call, or including the retry waits?

**Options:**
- A. Measure only the successful API call time
- B. Measure total time including all retry attempts and waits
- C. Measure the first attempt only
- D. Other (please describe)

**Recommended:** B - Total time including retries. This tells the student (and LangSmith) the real time the user waited for an answer.

**Why:** From the user's perspective, they care about total response time. If Gemini is slow and we retry twice, that's the actual delay.

[Answer]: B

---

## Question 4: Logging during retries
Should we log each retry attempt for debugging?

**Options:**
- A. Yes, log each attempt with the error message
- B. No, keep it silent; tenacity handles retry visibility
- C. Only log the final failure before raising GeminiAPIError
- D. Other (please describe)

**Recommended:** A - Log each retry attempt. This helps the student see what's happening during development and debugging.

**Why:** Learning visibility. The student should see when retries happen. We already have a logger configured in the file.

[Answer]: A

---

## Assumptions

1. **API key location**: The key is in `.env` as `GEMINI_API_KEY`, loaded by `load_dotenv()` at module import (already done in gemini_client.py).

2. **Model name**: Using `MODEL_NAME = "gemini-3.5-flash-lite"` as defined in gemini_client.py (not changing this).

3. **LangSmith integration**: The `@traceable` decorator is already configured and will read token counts from the returned dict's `usage_metadata` field (we just need to return the right structure).

4. **Retry behavior**: Using tenacity's decorator pattern (`@retry(...)`) applied to an inner function, as this is the cleanest way to separate retry logic from timing measurement.

5. **Test compatibility**: The tests use a fake client that returns a `SimpleNamespace` with `text` and `usage_metadata` attributes. Our code must work with both the fake (for tests) and real Gemini client (for live use).

# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up timing measurement
- [x] Add `start_time = time.time()` at the beginning of `call_gemini()` to record when the call started
- [x] This captures the start time before any retry attempts

**Why:** We need to measure the total duration including all retries, as this is what the user experiences.

---

### Step 2: Define the inner retry function
- [x] Create an inner function `_do_call()` inside `call_gemini()`
- [x] Add the `@retry` decorator from tenacity with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, then 2s, then 4s
- [x] Add a `before_sleep` callback to log retry attempts: `before_sleep=lambda retry_state: logger.warning(f"Gemini call failed, retrying (attempt {retry_state.attempt_number})...")`

**Why:** The retry decorator automatically catches exceptions and retries. The inner function pattern lets us measure total time outside the retry logic.

---

### Step 3: Implement the API call inside _do_call()
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** This is the actual call to Gemini as specified in the requirements. The retry decorator will catch any exceptions and retry automatically.

---

### Step 4: Call the inner function with error handling
- [x] Wrap `_do_call()` in a try/except block
- [x] In the try block: `response = _do_call()`
- [x] In the except block: catch any exception (after retries are exhausted) and raise `GeminiAPIError` with a message like `f"Gemini API failed after 3 attempts: {str(e)}"`

**Why:** After 3 failed attempts, tenacity raises the last exception. We catch it and convert it to `GeminiAPIError` so handler.py can show a friendly message to the user.

---

### Step 5: Extract the reply text
- [x] Get the reply text: `reply = getattr(response, "text", "")`
- [x] Use `getattr` with a default empty string to handle cases where `text` might be missing

**Why:** The response should have a `text` attribute, but if it's missing or empty, we return an empty string as specified in the requirements.

---

### Step 6: Extract token counts from usage_metadata
- [x] Get the usage metadata: `usage = response.usage_metadata`
- [x] Create the usage dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why:** These are the exact token counts Gemini charges for. LangSmith reads this dict to calculate cost.

---

### Step 7: Calculate duration and return result
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Return the complete dict: `{"reply": reply, "usage_metadata": usage_metadata_dict, "duration": duration}`

**Why:** This completes the function's contract, returning all three required fields.

---

### Step 8: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`

**Why:** This placeholder was just marking the function as incomplete.

---

## Code Structure Overview

The final structure will be:
```
def call_gemini(message_text, system_instruction):
    start_time = time.time()
    
    @retry(...)
    def _do_call():
        client = genai.Client(...)
        response = client.models.generate_content(...)
        return response
    
    try:
        response = _do_call()
    except Exception as e:
        raise GeminiAPIError(...)
    
    reply = getattr(response, "text", "")
    usage = response.usage_metadata
    usage_metadata = {...}
    duration = time.time() - start_time
    
    return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}
```

This keeps the code clean: timing outside, retry decorator on the call, error conversion after retries, then extract and return the data.

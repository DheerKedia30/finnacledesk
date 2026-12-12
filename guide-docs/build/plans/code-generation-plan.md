# Code Generation Plan - Module 1: The Gemini Call

This plan implements `call_gemini(message_text, system_instruction)` in `gemini_client.py`. Each checkbox will be ticked when that step is complete.

## Step 1: Set up the retry decorator
- [x] Add `@retry` decorator from tenacity above the function body, inside the existing `@traceable` decorator
- [x] Configure retry parameters: `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] This decorator will automatically retry the function when any exception is raised, up to 3 times total

**Why:** Tenacity handles retries declaratively. If the function raises any exception, tenacity catches it, waits, and tries again. After 3 failures it raises a `RetryError`.

## Step 2: Track start time
- [x] Record the start time using `time.time()` at the very beginning of the function
- [x] Store it in a variable like `start_time`

**Why:** We need total duration including retries, so we measure from the start of the first attempt to the end of the last.

## Step 3: Create the Gemini client and make the API call
- [x] Create a client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] This code will be retried automatically if it raises an exception

**Why:** This is the actual Gemini API call. The retry decorator wraps this, so if it fails (network error, 503, etc.), tenacity retries it.

## Step 4: Extract the reply text
- [x] Get the text from the response: `reply = getattr(response, "text", "")`
- [x] Use `getattr` with a default of "" to handle cases where text is missing

**Why:** The requirements say to return "" if there's no text. `getattr` safely handles both missing attributes and empty strings.

## Step 5: Extract and rename token counts
- [x] Get the usage metadata: `usage = response.usage_metadata`
- [x] Create the token dict with renamed fields: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why:** Gemini returns `prompt_token_count`, `candidates_token_count`, `total_token_count`, but handler.py expects `input_tokens`, `output_tokens`, `total_tokens`. We rename them here.

## Step 6: Calculate duration and return the result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict: `{"reply": reply, "usage_metadata": {token counts}, "duration": duration}`

**Why:** The duration includes all retries and waits. The returned dict format matches what handler.py expects and what LangSmith's @traceable reads.

## Step 7: Handle retry exhaustion
- [x] Wrap steps 3-6 in a try-except block that catches tenacity's `RetryError`
- [x] In the except block, raise `GeminiAPIError("Gemini API call failed after 3 attempts")`
- [x] Actually, we need to structure this differently: the @retry decorator should be on an inner function, and the outer function handles the RetryError

**Revised approach:** 
- [x] Create an inner function `_make_call()` with the @retry decorator that does steps 3-5
- [x] The outer function (call_gemini) records start time, calls `_make_call()`, catches RetryError, calculates duration, and returns/raises appropriately

**Why:** We need to catch the RetryError after all retries fail and convert it to GeminiAPIError. But we also need to track duration even on failure. This structure keeps timing in the outer scope and retry logic in the inner function.

## Final structure

```python
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_call():
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(...)
        reply = getattr(response, "text", "")
        usage = response.usage_metadata
        return reply, usage
    
    try:
        reply, usage = _make_call()
        duration = time.time() - start_time
        return {
            "reply": reply,
            "usage_metadata": {...},
            "duration": duration
        }
    except RetryError:
        raise GeminiAPIError("Gemini API call failed after 3 attempts")
```

## Checklist verification before coding

- [x] Uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))`
- [x] Retry configured with `stop_after_attempt(3)` and `wait_exponential`
- [x] The existing `@traceable` line stays unchanged (we add @retry on an inner function, not on call_gemini itself)

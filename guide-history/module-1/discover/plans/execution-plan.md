# Execution Plan - Module 1: The Gemini Call

## Files to change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` function. Everything else in this file stays unchanged (imports, MODEL_NAME, GeminiAPIError class, @traceable decorator).

**Changes:**
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with model, contents, and config parameters
- Wrap the call with tenacity's `@retry` decorator for automatic retry with exponential backoff
- Track total duration from start to finish using `time.time()`
- Extract reply text from the response (use `getattr` to safely handle missing text)
- Extract token counts from `response.usage_metadata` and rename fields
- Return a dict with "reply", "usage_metadata", and "duration" keys
- Catch tenacity's RetryError after 3 failed attempts and raise GeminiAPIError

## Tests to write

No new test files needed. The existing `tests/test_module1.py` has all tests:
- 6 tests with a fake Gemini client (no API key needed)
- 1 live test that's skipped unless `RUN_LIVE=1` is set

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all 6 tests must pass
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with token counts > 0
3. **Integration tests:** `uv run check.py` - all 7 checks must pass

## What we will NOT do

- Not changing any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, the test file)
- Not modifying the `@traceable` decorator or its parameters
- Not validating the API key's presence (let Gemini's error become a retry, then GeminiAPIError)
- Not adding logging for the API key or response details
- Not adding features beyond the requirements (no request caching, no connection pooling, no advanced error classification)
- Not changing library versions in `pyproject.toml`

## Implementation approach

This is a single unit of work: implement one function with retry logic. The tenacity library handles retries declaratively with a decorator, so we don't need manual retry loops. We'll:

1. Add the `@retry` decorator with the right parameters
2. Implement the function body in a try-except to catch all exceptions after retries
3. Measure duration by recording start time before the retry block and end time after
4. Extract and transform the response data into the required dict format

# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send user questions to Google's Gemini API and return the answer with accurate token counts. The function must retry transient failures and report total call duration, enabling FinnacleDesk to answer reliably and track AI costs.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` with the specified model, message text, and system instruction. The system instruction tells Gemini its role (the FinnacleDesk assistant).

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return the reply text
Return the response's text in a dict under the key "reply". If Gemini returns no text or an empty string, return "" (not an error).

**Test:** `test_it_returns_the_answer` checks that "reply" contains Gemini's text.

### FR3: Return real token counts
Read token counts from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and return them in the dict under "usage_metadata" with renamed keys: `input_tokens`, `output_tokens`, `total_tokens`. Never estimate or invent these numbers: LangSmith calculates cost from them.

**Test:** `test_it_returns_the_real_token_counts` verifies the dict has the exact token counts from the response, with the correct key names.

### FR4: Retry on failure
If the API call fails (any exception), retry up to 3 attempts total. Wait exponentially longer between attempts (1, 2, 4 seconds max). After 3 failures, raise `GeminiAPIError` with the message "Gemini API call failed after 3 attempts".

**Test:** `test_a_failure_is_retried` verifies a failed call is retried and succeeds on the second attempt. `test_it_gives_up_after_three_attempts` checks that 3 failures raise `GeminiAPIError` and no 4th attempt is made.

### FR5: Report total duration
Return the total time spent (in seconds) under the key "duration", including all retries and waits. This tells FinnacleDesk how long users actually waited.

**Test:** `test_it_reports_how_long_the_call_took` checks "duration" is a number >= 0.

## Guardrails

### GR1: API key stays in .env
The function reads the API key from the environment variable `GEMINI_API_KEY` only. The key must never be printed to logs, written to any file, or included in error messages.

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` only. No logger calls that include the key. The finish stage runs a grep check on staged files to ensure no keys are committed.

**Test:** Manual inspection of code and the key check at Finish: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### GR2: Keep existing structure intact
Only the body of `call_gemini()` changes. The `@traceable` decorator, imports, `MODEL_NAME`, and `GeminiAPIError` class remain unchanged. No other files are modified.

**Enforcement:** Code review against the locked test file and the given files.

**Test:** Execution plan checklist confirms only `gemini_client.py` changes.

## How requirements will be tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs six tests with a fake Gemini client. All must pass (the 7th test, marked "live", is skipped unless `RUN_LIVE=1`).

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real Gemini API and prints the response JSON. The "usage" field must show token counts > 0.

3. **Integration test:** `uv run check.py` runs seven checks including the chat endpoint. All must pass.

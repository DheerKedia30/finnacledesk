# Requirements Verification Questions - Module 1

## Question 1: Response handling when Gemini returns no text
When Gemini's response has no text field or the text is empty, what should `call_gemini()` return for the "reply" field?

A. Return the string "No response"  
B. Return an empty string ""  
C. Raise a GeminiAPIError  
D. Other (please describe)

**Recommended:** B - Return an empty string ""  
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, which explicitly handles this case.

[Answer]: B


## Question 2: Error types to retry
Which errors should trigger a retry? Should all exceptions be retried, or only specific network/transient errors?

A. Retry all exceptions (RuntimeError, ValueError, network errors, etc.)  
B. Retry only network-related exceptions (connection errors, timeouts, 503 errors)  
C. Retry only exceptions raised by the Gemini client  
D. Other (please describe)

**Recommended:** A - Retry all exceptions  
**Reason:** The test file uses RuntimeError("503 The model is overloaded") to simulate failures. Unless we distinguish transient from permanent errors, retrying all exceptions is simpler and matches the test expectation.

[Answer]: A


## Question 3: GeminiAPIError message format
When all 3 retry attempts fail, what message should the GeminiAPIError contain?

A. The original exception's message  
B. A generic message like "Gemini API call failed after 3 attempts"  
C. A message with retry details like "Failed after 3 attempts: [original error]"  
D. Other (please describe)

**Recommended:** B - A generic message like "Gemini API call failed after 3 attempts"  
**Reason:** The rule says "raise GeminiAPIError with a short message." A generic message is short and clear, while including the original error might expose internal details.

[Answer]: B


## Question 4: Duration measurement scope
Should the "duration" field include the time spent in all retry attempts, or only the final successful call?

A. Only the final successful call  
B. Total time including all retries and waits  
C. Other (please describe)

**Recommended:** B - Total time including all retries and waits  
**Reason:** The docstring says "the seconds the call took, including any retries." This matches what a service desk needs to monitor: the real end-to-end time the user waits.

[Answer]: B


## Question 5: Token count field names
The response's `usage_metadata` has fields `prompt_token_count`, `candidates_token_count`, `total_token_count`. Should the returned dict use these exact names or rename them?

A. Keep the same names (prompt_token_count, candidates_token_count, total_token_count)  
B. Rename to input_tokens, output_tokens, total_tokens  
C. Other (please describe)

**Recommended:** B - Rename to input_tokens, output_tokens, total_tokens  
**Reason:** The docstring explicitly says the returned dict should have `{"input_tokens", "output_tokens", "total_tokens"}`, and the test checks these exact names. Also, `handler.py` uses `tokens["input_tokens"]` to read them.

[Answer]: B


## Assumptions

1. **LangSmith tracing works automatically:** The `@traceable` decorator on `call_gemini()` will automatically log the call if the dict we return contains a "usage_metadata" field with token counts. We don't need to call LangSmith directly.

2. **Tenacity's retry decorator:** We'll use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` from tenacity to handle retries declaratively, rather than writing manual retry loops.

3. **API key presence:** We assume `os.getenv("GEMINI_API_KEY")` returns a valid key. The function doesn't need to validate the key's presence; if it's missing, the Gemini client will raise an error that gets caught and retried, then becomes a GeminiAPIError after 3 attempts.

4. **Empty message text:** We assume the caller (handler.py) has already validated that message_text is not empty. The function doesn't need to check this.

5. **Thread safety not required:** Since FinnacleDesk is a single-user laptop application, we don't need thread-safe retry state or connection pooling.

6. **System instruction is always provided:** The handler always passes a system instruction. If it were None or empty, we'd still pass it to Gemini (the API can handle it).

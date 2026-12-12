# Test Report - Module 1: The Gemini Call

## Unit Tests

**Command:** `uv run pytest tests/test_module1.py`

**Result:**
```
......s                                                               [100%]
6 passed, 1 skipped in 4.80s
```

**Status:** ✅ All 6 unit tests passed. The 7th test (live Gemini test) was skipped as expected.

## CLI Test

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with your HR, IT, and internal service inquiries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.32,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 1.32
  }
}
```

**Status:** ✅ Gemini returned a reply with real token counts: input_tokens=44, output_tokens=38, total_tokens=82 (all > 0).

## Integration Tests

**Command:** `uv run check.py`

**Result:**
```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================

PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply

============================================================

Results: 7/7 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✅ All 7 integration checks passed.

## Chat Endpoint Test

**Command:** Direct POST to `/api/chat` via TestClient

**Result:**
```
Status: 200
Reply: I am FinnacleDesk, the FinWorks employee service desk assistant...
Usage: {
  "ai_calls": 1,
  "input_tokens": 44,
  "output_tokens": 44,
  "total_tokens": 88,
  "seconds": 1.13
}
```

**Status:** ✅ Chat endpoint returns reply with usage metadata.

## Summary

All tests passed successfully:
- ✅ 6/6 unit tests with fake Gemini client
- ✅ CLI test shows real token counts from Gemini API
- ✅ 7/7 integration checks pass
- ✅ Chat endpoint works via HTTP POST

The `call_gemini()` function:
- Calls Gemini API correctly with the specified parameters
- Returns real token counts (never estimates them)
- Retries up to 3 times with exponential backoff
- Reports total duration including retries
- Raises GeminiAPIError after 3 failed attempts

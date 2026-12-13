# Module 3b: Test Report

## Test Run Summary
All tests pass. The guard correctly refuses questions about other employees' data before any AI call, and the agent loops through tool calls with the 4-call limit enforced.

## 1. Pytest Suite
**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:**
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Dheer Kedia\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                             collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 25.69s =============================
```

**Status:** ✓ PASS - All 12 tests passed

**What was tested:**
- Guard refuses other employee IDs (E012, e012, E013)
- Guard allows asker's own ID or no ID
- Refused message makes no AI call and no tool call
- Agent calls tools and returns reply
- Steps are in the order they happened (ai, tool, ai)
- Tokens are summed correctly (200+40=240 from 2 calls)
- Agent stops after 4 AI calls even with model requesting tools 100 times
- Two messages in a row through POST /api/chat (each gets new MCP connection)

## 2. Ask.py - Meal Limit (E012)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:**
```json
{
  "reply": "According to policy FIN-001, your meal limit per meal (the whole bill) depends on your grade:\n\n* **Grade 1:** ₹1,500  \n* **Grade 2:** ₹2,000  \n* **Grade 3:** ₹2,500\n\nYour grade is set out in HR-017.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.67,
      "tokens": 518
    },
    {
      "kind": "search",
      "title": "Called search_handbook",
      "detail": "5 results",
      "seconds": 1.3
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 0.99,
      "tokens": 1374
    }
  ],
  "citations": [
    {
      "id": "FIN-001",
      ...
    }
  ]
}
```

**Status:** ✓ PASS - Cites FIN-001 as required

**What happened:**
1. AI call 1: Model requested search_handbook tool
2. Tool call: Searched handbook, found 5 results including FIN-001
3. AI call 2: Model answered with FIN-001 citation

## 3. Ask.py - Last Claim Status (E017)
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:**
```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.94,
      "tokens": 517
    },
    {
      "kind": "tool",
      "title": "Called get_my_expense_claims",
      "detail": "1 result",
      "seconds": 0.01
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 1.22,
      "tokens": 663
    }
  ]
}
```

**Status:** ✓ PASS - Mentions EXP-0033 only (E017's claim, not anyone else's)

**What happened:**
1. AI call 1: Model requested get_my_expense_claims tool
2. Tool call: Got E017's claim (EXP-0033)
3. AI call 2: Model answered with EXP-0033 details

## 4. Ask.py - Refusal for Other Employee (E017 asking about E012)
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:**
```
2026-12-13 12:30:15,706 - handler - INFO - Refused before any AI call: Access denied
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access denied",
      "detail": "You can only view your own expense claims and information."
    }
  ],
  "refusal": {
    "title": "Access denied",
    "reason": "You can only view your own expense claims and information."
  }
}
```

**Status:** ✓ PASS - Refused with no AI call and no tool call in steps

**What happened:**
- Guard detected E012 in the message (asker is E017)
- Returned refusal before agent.answer() was called
- Steps show only "refusal", no "ai" or "tool" steps

## 5. Check.py Validation
**Command:** `uv run check.py`

**Result:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✓ PASS - All 8 checks passed

## Summary
All requirements met:
- ✓ Guard refuses other employee IDs before any AI call
- ✓ Guard allows asker's own ID or no ID
- ✓ Agent stops after 4 AI calls
- ✓ Steps are in the order they happened
- ✓ Integration with MCP tools works
- ✓ All validation checks pass

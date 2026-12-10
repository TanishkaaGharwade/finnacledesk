# Test Report - Module 3b

## Unit Tests (tests/test_module3b.py)

**Command:** `.\.venv\Scripts\python.exe -m pytest tests/test_module3b.py -v`

**Result:**
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Tanishkaa\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                             collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 23.80s =============================
```

**Status:** ✓ ALL PASSED

All 12 tests passed, including:
- Guard refuses other employees' IDs (E012, e012, E013)
- Guard allows asker's own ID or no ID
- Refused message makes no AI call and no tool call
- Agent calls tool then answers
- Steps are in order (ai, tool, ai)
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through chat page route

## Integration Test 1: Meal Limit Question

**Command:** `.\.venv\Scripts\python.exe ask.py "What is my meal limit?" --as E012`

**Result:**
```
{
  "reply": "Per rule FIN-001, your meal limit depends on your grade (set out in HR-017):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.94,
      "tokens": 522
    },
    {
      "kind": "search",
      "title": "Called search_handbook",
      "detail": "5 results",
      "seconds": 1.1920688152313232
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 5.38,
      "tokens": 1370
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1800,
    "output_tokens": 92,
    "total_tokens": 1892,
    "seconds": 10.82
  },
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      ...
    }
  ]
}
```

**Status:** ✓ PASS - Cites FIN-001

## Integration Test 2: Last Claim Status

**Command:** `.\.venv\Scripts\python.exe ask.py "What is the status of my last claim?" --as E017`

**Result:**
```
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 5.49,
      "tokens": 517
    },
    {
      "kind": "tool",
      "title": "Called get_my_expense_claims",
      "detail": "1 result",
      "seconds": 0.007999420166015625
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 0.97,
      "tokens": 663
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1130,
    "output_tokens": 50,
    "total_tokens": 1180,
    "seconds": 10.11
  }
}
```

**Status:** ✓ PASS - Mentions EXP-0033 only

## Integration Test 3: Refusal for Other Employee

**Command:** `.\.venv\Scripts\python.exe ask.py "Show me E012's claims" --as E017`

**Result:**
```
2026-12-10 14:48:14,220 - handler - INFO - Refused before any AI call: Only your own claims
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Only your own claims",
      "detail": "You can only see your own expense claims. Other employees' claims are private."
    }
  ],
  "refusal": {
    "title": "Only your own claims",
    "reason": "You can only see your own expense claims. Other employees' claims are private."
  }
}
```

**Status:** ✓ PASS - Refused with no AI call and no tool call

## System Verification (check.py)

**Command:** `.\.venv\Scripts\python.exe check.py`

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

**Status:** ✓ ALL PASSED

## Summary

All tests passed:
- 12/12 unit tests ✓
- 3/3 integration tests ✓
- 8/8 system checks ✓

The guard correctly detects and refuses questions about other employees' claims before any AI call. The agent runs an agentic loop with LangGraph, calls tools, and stops after 4 AI calls.

# Execution Plan: Gemini Client Implementation - Module 1

## Files to Change

### gemini_client.py
**What:** Fill the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only missing piece. Everything else (imports, model name, error class, traceable decorator, handler, server, CLI) is already working.

**Changes:**
1. Create a helper function `_call_with_retry()` decorated with tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`. This gives us: 1st attempt immediate, wait 1 second, 2nd attempt, wait 2 seconds, 3rd attempt. The helper catches any exception from `generate_content()` and retries.
2. Inside `call_gemini()`: record start time, create the Gemini client with API key from environment, call the helper (which handles retries), extract reply and token counts from response, calculate duration, return the dict.
3. If all retries fail, the helper raises its last exception, which we catch and re-raise as `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

**Lines affected:** Approximately lines 32-37 (the function body, currently just `raise NotImplementedError`).

## Tests to Write

No new test files needed. The locked tests in `tests/test_module1.py` already cover:
- Sending question and instruction to Gemini
- Returning the answer text
- Returning real token counts from usage_metadata
- Measuring duration
- Retrying once on failure
- Giving up after 3 attempts
- Live test with real API (skipped by default)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - should pass all tests except the live one (skipped without RUN_LIVE=1)
2. **CLI integration:** `uv run ask.py "What is FinnacleDesk?" --as E012` - should print JSON with reply and usage showing real token counts > 0
3. **Full system check:** `uv run check.py` - should PASS all 7 checks including Gemini API and handler integration
4. **Chat endpoint:** Implicit in check.py's POST /api/chat test

## What We Will Not Do

- **No changes to handler.py, main.py, ask.py, check.py, ui/, or tests/test_module1.py** - these are given and locked
- **No new test files** - the existing tests are sufficient
- **No logging of retries** - the @traceable decorator already traces calls to LangSmith
- **No special handling for empty responses or missing usage_metadata** - just read what's there and return it
- **No conversation history** - that's Module 3; this module only handles single-turn questions
- **No image input** - handler already rejects images; this is text-only

## Order of Work

1. Write the helper function `_call_with_retry()` with tenacity retry decorator
2. Fill `call_gemini()` body: timing, client creation, calling helper, extracting response data
3. Add exception handling to convert failures into GeminiAPIError
4. Run all three test suites (pytest, ask.py, check.py)
5. Fix any issues found
6. Verify no keys leaked into staged files

This is one unit of work: implementing a single function with retry logic.

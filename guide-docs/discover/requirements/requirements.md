# Requirements: Gemini Client Implementation - Module 1

## Goal

Implement `call_gemini(message_text, system_instruction)` to reliably ask Google's Gemini model a question and return its answer with accurate token counts. This function is the core AI integration: every employee question flows through it, so it must handle transient failures gracefully and report the real usage that LangSmith needs for cost tracking.

## Functional Requirements

### FR1: Call Gemini API with question and system instruction
Create a Gemini client using the API key from environment variable `GEMINI_API_KEY`, then call `generate_content()` with the specified model name, the user's message text, and a system instruction that sets the assistant's behavior.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the call includes model name, message text, and system instruction in the expected format.

### FR2: Return the response text and real token counts
Extract the reply text from the response (or empty string if none), and read three token counts from `usage_metadata`: `prompt_token_count` (rename to `input_tokens`), `candidates_token_count` (rename to `output_tokens`), and `total_token_count` (rename to `total_tokens`). Return these in a dictionary.

**Test:** `test_it_returns_the_answer` checks the reply text, and `test_it_returns_the_real_token_counts` verifies the token counts come from the response's `usage_metadata` with the correct field names.

### FR3: Measure total duration including retries
Time the entire operation from start to finish. If the call succeeds on the first try, duration is just that call's time. If retries happen, include the wait time between attempts.

**Test:** `test_it_reports_how_long_the_call_took` checks that `duration` is a non-negative number.

### FR4: Retry up to 3 attempts with exponential backoff
If `generate_content()` raises any exception, wait and try again. Allow 3 attempts total (1 original + 2 retries), with exponentially increasing wait times (1 second, then 2 seconds, capped at 4 seconds). If all 3 attempts fail, raise `GeminiAPIError` with message "Gemini API unavailable after 3 attempts".

**Test:** `test_a_failure_is_retried` confirms that one failure triggers a second attempt that succeeds, and `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts happen before raising `GeminiAPIError`.

## Guardrails

### GR1: API key never leaves the environment
The key is read from `.env` via `os.getenv("GEMINI_API_KEY")` and passed directly to the Gemini client. It must never be printed to stdout/stderr, written to a file, or logged. The `@traceable` decorator is already configured to exclude sensitive data.

**Enforcement:** Code review confirms no print/log/write statements touch the API key variable. The key check at Finish stage scans staged files for leaked keys.

### GR2: Token counts are always read from the response
LangSmith calculates cost from the `usage_metadata` in the returned dictionary. These numbers must come directly from Gemini's response object, never estimated, hardcoded, or invented. If `usage_metadata` is somehow missing, read what's available; don't substitute fake values.

**Enforcement:** Test `test_it_returns_the_real_token_counts` asserts the counts match the fake response's `usage_metadata`, proving they're read not invented. Code review confirms no fallback defaults or calculations.

### GR3: Keep the @traceable decorator intact
The `@traceable` line above `call_gemini()` is given and must not be moved, modified, or removed. It's how LangSmith traces each AI call with its model, tokens, and cost. The decorator reads `usage_metadata` from the returned dict.

**Enforcement:** Code review confirms the `@traceable` line remains exactly as given in the original file.

## Success Criteria

The implementation is complete when:

1. **All unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped without RUN_LIVE=1).

2. **CLI tool shows real response:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply string and usage showing `input_tokens`, `output_tokens`, and `total_tokens` all greater than zero.

3. **Full system check passes:** `uv run check.py` reports PASS for all checks including the Gemini API test and handler integration.

4. **No keys in staged files:** The key check `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing.

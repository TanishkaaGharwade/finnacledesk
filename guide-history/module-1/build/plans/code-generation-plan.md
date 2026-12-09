# Code Generation Plan: Gemini Client Implementation - Module 1

## Steps

### Step 1: Create the retry-decorated helper function
- [x] Write `_call_with_retry(client, message_text, system_instruction)` function above `call_gemini()`
- [x] Add tenacity decorator: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the helper: call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object
- [x] This helper will automatically retry on any exception, waiting 1 second then 2 seconds between attempts

### Step 2: Implement timing logic in call_gemini()
- [x] Remove the `raise NotImplementedError` line
- [x] Add `start_time = time.time()` at the beginning of the function
- [x] Later we'll calculate `duration = time.time() - start_time` after the call completes (including all retries)

### Step 3: Create Gemini client and call the helper
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Wrap the helper call in try/except to catch all exceptions after 3 attempts
- [x] Inside try block: `response = _call_with_retry(client, message_text, system_instruction)`
- [x] Inside except block: `raise GeminiAPIError("Gemini API unavailable after 3 attempts")`

### Step 4: Extract response data and calculate duration
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Read token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Map to dict keys: `input_tokens`, `output_tokens`, `total_tokens`
- [x] Calculate `duration = time.time() - start_time`

### Step 5: Return the structured dictionary
- [x] Return dict with three keys:
  - `"reply"`: the extracted text
  - `"usage_metadata"`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `"duration"`: the total time in seconds
- [x] The `@traceable` decorator (already in place) will read this dict for LangSmith tracing

### Step 6: Run unit tests
- [x] Execute `uv run pytest tests/test_module1.py`
- [x] Verify all tests pass (live test skipped)
- [x] Check test output for any failures

### Step 7: Run CLI integration test
- [x] Execute `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify it prints JSON response with reply text
- [x] Verify usage shows real token counts > 0

### Step 8: Run full system check
- [x] Execute `uv run check.py`
- [x] Verify all 7 checks PASS
- [x] Confirm Gemini API check and handler integration work

### Step 9: Review and verify
- [x] Confirm `@traceable` line unchanged
- [x] Confirm no API key printed or logged
- [x] Confirm token counts come from response, not hardcoded
- [x] Confirm retry logic allows exactly 3 attempts

## Implementation Notes

**Why a separate helper function:** Tenacity's `@retry` decorator needs to wrap the actual API call, but we need to time the entire operation (including retries) and format the response in `call_gemini()`. Separating these concerns makes the code cleaner.

**Error handling:** Any exception from `generate_content()` triggers a retry. After 3 failed attempts, tenacity lets the last exception through, which we catch and convert to `GeminiAPIError` with a friendly message.

**Token count mapping:** The API response has `prompt_token_count` (what the user sent), `candidates_token_count` (what Gemini generated), and `total_token_count` (sum of both). We rename these to the more intuitive `input_tokens`, `output_tokens`, and `total_tokens`.

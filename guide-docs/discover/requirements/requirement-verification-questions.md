# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on partial failures
If the Gemini API returns a response but it's empty (no text), should we:
- **A) Return the empty response as-is** (recommended)
- B) Treat it as a failure and retry
- C) Raise GeminiAPIError immediately
- D) Other (please describe)

**Why A is recommended:** An empty response might be valid (e.g., content filtering). The handler can decide how to present it to the user.

[Answer]:A

---

## Question 2: What exceptions should trigger a retry?
Should the retry logic catch:
- **A) All exceptions from generate_content()** (recommended)
- B) Only specific Google API exceptions (like 503, rate limits)
- C) Only RuntimeError and subclasses
- D) Other (please describe)

**Why A is recommended:** Network issues, transient errors, and API overload can manifest as different exception types. Retrying all failures is safest for a production service.

[Answer]: A - Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 3: Duration measurement across retries
When a call needs retries, should the returned `duration` include:
- **A) The total time including all retry waits** (recommended)
- B) Only the successful call's duration
- C) Only the actual API call time (excluding waits)
- D) Other (please describe)

**Why A is recommended:** Total duration tells the user how long their question actually took to answer, which matters for the user experience.

[Answer]: A

---

## Question 4: Error message in GeminiAPIError
When all 3 attempts fail, what should the error message say:
- **A) "Gemini API unavailable after 3 attempts"** (recommended)
- B) Include the last exception's message
- C) A custom message describing the specific failure
- D) Other (please describe)

**Why A is recommended:** It's clear, concise, and doesn't leak internal details. The handler shows a friendly version to the employee anyway.

[Answer]: A

---

## Question 5: Token count field names in returned dict
The response's `usage_metadata` has `prompt_token_count`, `candidates_token_count`, and `total_token_count`. Should the returned dict use:
- **A) Shorter names: input_tokens, output_tokens, total_tokens** (recommended)
- B) The exact field names from the API
- C) Different names like user_tokens, assistant_tokens
- D) Other (please describe)

**Why A is recommended:** The docstring specifies these names, and they match common AI terminology (input = prompt, output = completion).

[Answer]:A

---

## Question 6: Handling missing usage_metadata
If the API response doesn't have `usage_metadata` (edge case), should we:
- **A) Return zeros for all token counts** (recommended)
- B) Raise GeminiAPIError
- C) Retry the call
- D) Other (please describe)

**Why A is recommended:** The call succeeded, so we return what we can. Zero tokens signal to the handler that something unusual happened, but the desk can still show the reply.

[Answer]:A, Don't handle specially. Read the token counts from usage_metadata, mapped as in the answer about token names.


## 7. Should each retry be logged? 
[Answer]: No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The `@traceable` decorator must stay exactly as written** - it's how LangSmith reads the usage_metadata from the returned dict to calculate cost.

2. **The function signature and return type are fixed** - the handler expects a dict with "reply", "usage_metadata", and "duration" keys.

3. **Tenacity's decorators go on a helper function, not on `call_gemini()` itself** - because we need to time the entire operation including retries, and the `@traceable` decorator needs to stay on top.

4. **The model name and API key environment variable names are correct** - `MODEL_NAME = "gemini-3.5-flash-lite"` and `GEMINI_API_KEY` in `.env`.

5. **We only implement text-to-text** - no image input (Module 1 scope). The handler already rejects image messages.

6. **No conversation history in this module** - `call_gemini()` takes only the current message and system instruction. History comes in Module 3.

Please fill in `[Answer]:` under each question (you can just write A, B, C, or D), or tell me if any assumptions need correction.

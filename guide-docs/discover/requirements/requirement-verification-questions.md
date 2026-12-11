# Requirements Verification Questions - Module 5

## Questions

### 1. Token validation strictness
When `check_token()` finds a malformed token (wrong number of parts, non-hex signature, non-digits in expiry, wrong claim ID format, wrong decision word), should it:

**A. Return ("invalid", "", "") immediately without checking the signature** ✓ Recommended  
B. Still verify the signature even if the format is wrong  
C. Return different outcomes for different format errors (e.g., "malformed" vs "invalid")  
D. Other (please describe)

**Why A:** The docstring says check the form first, then the signature. Checking a signature on malformed data wastes CPU cycles and could expose timing information. The tests confirm this: they expect ("invalid", "", "") for badly formed tokens.

[Answer]: Invalid wins: check the form and the signature before the expiry. Sign the first three parts joined by dots, and compare signatures with hmac.compare_digest, never ==.A

---

### 2. Expiry boundary condition
When `now` equals `expires_at` exactly (e.g., both are 1800172800), should the token be considered:

**A. Expired** ✓ Recommended  
B. Still valid (only expired when now > expires_at)  
C. Invalid rather than expired  
D. Other (please describe)

**Why A:** The docstring says "now is at or after the expiry" means expired. The test `test_an_expired_link_is_refused` confirms this by checking `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: No: at or after the expiry it is expired. A

---

### 3. Database transaction handling in record_decision
Since `record_decision()` must not commit and `approvals.py` owns the transaction, should the function:

**A. Only execute the UPDATE and return the row count result, no transaction control** ✓ Recommended  
B. Use a savepoint for safety  
C. Check for any existing transaction before proceeding  
D. Other (please describe)

**Why A:** The rule explicitly says "record_decision() doesn't commit; approvals.py runs it inside its own transaction." Looking at `approvals.py`, the `decide()` function manages BEGIN IMMEDIATE and COMMIT/ROLLBACK explicitly, so `record_decision()` should just do its UPDATE and return the boolean result.

[Answer]: record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't.

---

### 4. Claim ID format validation
The docstring says "claim IDs look like EXP-0035". Should `check_token()` validate that the claim_id part matches this pattern?

**A. Yes, reject tokens where claim_id doesn't match the pattern EXP-\d+** ✓ Recommended  
B. No, any non-empty string is acceptable as a claim_id  
C. Only validate that it's not empty  
D. Other (please describe)

**Why A:** The docstring explicitly states "claim IDs look like EXP-0035" as part of the form checking. The TOKEN_PATTERN in `approvals.py` uses `(EXP-\d+)` which confirms this exact format.

[Answer]: Yes.

---

### 5. Signature comparison safety
The rule requires using `hmac.compare_digest` instead of `==` to prevent timing attacks. Should this apply:

**A. Only when comparing the final HMAC signatures** ✓ Recommended  
B. To all string comparisons in check_token (decision, claim_id, etc.)  
C. Only in production, tests can use ==  
D. Other (please describe)

**Why A:** `hmac.compare_digest` is specifically designed for comparing cryptographic secrets. Using it for other comparisons (like checking if decision == "approve") is unnecessary and doesn't add security. The rule explicitly says "compare signatures with hmac.compare_digest".

[Answer]: Return ('invalid', '', ''). A

---

### 6. Decision values in record_decision
The function receives `new_status` as a parameter. Should it validate that this is either "approved" or "rejected"?

**A. No validation needed, trust the caller** ✓ Recommended  
B. Yes, validate and raise an error if it's not "approved" or "rejected"  
C. Yes, but just ignore invalid values silently  
D. Other (please describe)

**Why A:** `record_decision()` is an internal function called only by `approvals.py`. Looking at `approvals.py`'s `decide()` function, it always passes `DECISIONS[decision]` which maps "approve" → "approved" and "reject" → "rejected". The function signature accepts any string for `new_status`, trusting that the calling code has already validated it.

[Answer]: No, the locked tests are enough. The secret key stays in data/approval.key; it is never printed, logged or committed.

---

## Assumptions

1. **Python standard library only**: The `hmac` and `hashlib` modules from Python's standard library are sufficient. No external cryptography libraries are needed.

2. **UTF-8 encoding**: When converting the payload string to bytes for HMAC, we'll use UTF-8 encoding (Python's default).

3. **Lowercase hexadecimal**: The signature must be 64 lowercase hexadecimal characters. The `hexdigest()` method returns lowercase by default.

4. **Token structure is strict**: The token has exactly four parts separated by dots: `claim_id.decision.expires_at.signature`. Any deviation (too few or too many parts) is invalid.

5. **Database error handling**: Since `approvals.py` wraps the call in a transaction with explicit error handling, `record_decision()` can let any database exceptions propagate up.

6. **No logging**: The functions in `links.py` don't log anything. All logging is handled by `approvals.py`.

7. **Thread safety**: SQLite's row locking and the guarded UPDATE provide sufficient concurrency control. No additional locking mechanism is needed in `record_decision()`.

# Requirements - Module 5

## Goal
Managers approve or reject claims through signed links. Links cannot be forged (cryptographic signature), and only the first click counts (atomic database update).

## Functional Requirements

**FR1: sign()** - HMAC-SHA256 signature of payload (UTF-8) with key, returns 64 lowercase hex characters. Test: `test_the_signature_is_hmac_sha256_in_hex`.

**FR2: make_token()** - Returns `claim_id.decision.expires_at.signature`. The signature covers the first three parts joined by dots. Test: `test_a_good_link_works`.

**FR3: check_token()** - Validates token, returns (outcome, claim_id, decision).
- Validation order: form, signature, expiry. Invalid wins over expired.
- Form: 4 parts, claim_id matches `EXP-\d+`, decision is approve/reject, expiry is 1-12 digits, signature is 64 hex.
- Signature: compare using `hmac.compare_digest`, never `==`, to prevent timing attacks.
- Expiry: at or after the expiry time, token is expired.
- Returns: ("invalid", "", "") for bad form/signature, ("expired", claim_id, decision) for expired, ("ok", claim_id, decision) for valid.
- Tests: `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, `test_an_expired_link_is_refused`.

**FR4: record_decision()** - Records decision only if claim is waiting. Returns True if first click, False otherwise.
- One UPDATE: `WHERE claim_id = ? AND status = 'manager_review'`. Row count indicates success.
- No separate read (prevents race condition where two clicks both see "waiting").
- Sets `status` to new_status, `decided_by` to 'manager'.
- Does not commit; `approvals.py` owns the transaction.
- Tests: `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`.

## Guardrails

**G1: No forged links** - HMAC-SHA256 prevents tampering. `hmac.compare_digest` prevents timing attacks. Secret key in `data/approval.key` is never printed, logged, or committed.

**G2: First click wins** - Atomic UPDATE with WHERE clause ensures only one decision succeeds, even with concurrent clicks.

**G3: No expired links** - Token rejected at or after expiry. Expiry is part of signed payload.

## Testing
Locked tests in `test_module5.py` cover all requirements. Integration tests via `approvals.py` commands. Style checked by `check.py`.

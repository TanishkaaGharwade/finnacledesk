# Execution Plan - Module 5

## Files to Change

**links.py** - Fill in four functions:
1. `sign()` - HMAC-SHA256 signature using `hmac` and `hashlib` modules
2. `make_token()` - Build token string with signature
3. `check_token()` - Validate format, signature (using `hmac.compare_digest`), and expiry
4. `record_decision()` - Atomic UPDATE with WHERE clause

No other files change.

## Tests to Run

1. `uv run pytest tests/test_module5.py` - Locked tests for the four functions
2. `uv run pytest` - All tests including earlier modules
3. `uv run approvals.py list` - Shows waiting claim with links
4. `uv run approvals.py decide "<link>"` - Records decision once
5. `uv run check.py` - Style and best practices

## What We Will Not Do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or print statements in `links.py`
- Manage transactions in `record_decision()` (caller owns it)
- Read status before updating (race condition)
- Use `==` for signature comparison (timing attack vulnerability)

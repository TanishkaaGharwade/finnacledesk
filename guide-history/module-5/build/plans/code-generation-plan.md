# Code Generation Plan - Module 5

## Steps

- [x] Import `hmac`, `hashlib`, and `re` modules at top of `links.py`
- [x] Implement `sign()` - create HMAC-SHA256, return lowercase hexdigest
- [x] Implement `make_token()` - join first three parts with dots, call sign(), append signature
- [x] Implement `check_token()` - validate form with regex, verify signature with `hmac.compare_digest`, check expiry, return appropriate tuple
- [x] Implement `record_decision()` - execute UPDATE with WHERE clause, return boolean based on rowcount
- [x] Run `uv run pytest tests/test_module5.py`
- [x] Run `uv run pytest` 
- [x] Run `uv run approvals.py list`
- [x] Run `uv run approvals.py decide "<link>"` twice
- [x] Run `uv run check.py`
- [x] Write test report

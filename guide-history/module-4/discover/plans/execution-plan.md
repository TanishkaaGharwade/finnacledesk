# Execution Plan: Module 4

## Files to change
1. `claim_rules.py`: Replace the `NotImplementedError` in `decide_claim()` with the implementation of the three business rules.

## Files not changed
- `claim_decision.py`: Given, already gathers inputs and adds desk guardrails.
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: Given, support the receipt flow.
- `tests/test_module4.py`: Locked test file, do not change.
- All other project files remain unchanged.

## Implementation steps

### Step 1: Parse the expense date
Convert `claim["expense_date"]` from string "YYYY-MM-DD" to a `datetime.date` object using `date.fromisoformat()`.

### Step 2: Build the duplicate detection set
Create a set of (normalized_vendor, expense_date) tuples from `earlier_claims`. Normalize each vendor by converting to uppercase and collapsing spaces: `" ".join(vendor.strip().upper().split())`. Parse each earlier claim's expense_date string to a date object.

### Step 3: Check FIN-001 meal limit
- Look up `claim["grade"]` in `rules["meal_limit"]`.
- If the grade is not in the dict (empty string or unknown grade), the check fails.
- If the grade is found, compare `claim["amount"]` <= limit. At or under passes, over fails.
- Record the check with rule_id "FIN-001", name "Meal limit for grade", checked showing the amount and limit with rupee formatting, and passed True/False.

### Step 4: Check FIN-003 deadline
- Calculate age as `(today - expense_date).days`.
- Compare `age <= rules["max_age_days"]` (30 or fewer days passes).
- Record the check with rule_id "FIN-003", name "Claim age deadline", checked showing the date and age, and passed True/False.

### Step 5: Check FIN-008 duplicate
- Normalize the claim's vendor the same way as the set.
- Check if `(normalized_vendor, expense_date)` is in the duplicate set.
- Record the check with rule_id "FIN-008", name "Duplicate detection", checked showing the vendor and date, and passed True/False.

### Step 6: Decide based on check results
- If FIN-008 failed (duplicate), return {"decision": "refused", "decided_by": "FIN-008", "checks": [...]}.
- Else if FIN-003 failed (late), return {"decision": "refused", "decided_by": "FIN-003", "checks": [...]}.
- Else if FIN-001 failed (over limit or no limit), return {"decision": "manager_review", "decided_by": "", "checks": [...]}.
- Else all passed, return {"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}.

## Tests to run
1. `uv run pytest tests/test_module4.py` — the locked tests for this module.
2. `uv run pytest` — all tests including earlier modules.
3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — end-to-end test expecting "Approved automatically (AUTO-001)".
4. `uv run check.py` — code quality checks.

## What we will not do
- Not changing any given files.
- Not adding new business rules beyond the three specified.
- Not adding error handling for malformed inputs (the tests pass well-formed data).
- Not adding logging, metrics, or other observability (this is a pure function for the course).

# Code Generation Plan: Module 4

## File: claim_rules.py

### Step 1: Import datetime.date if not already imported
- [x] Check the existing imports at the top of the file.
- [x] The file already has `from datetime import date`, so no change needed.

### Step 2: Create helper function to format rupees
- [x] Add a helper function `_rupees(amount: float) -> str` that formats amounts as "₹1,200" (whole numbers) or "₹1,234.56" (with decimals).
- [x] Use `f"₹{amount:,.0f}"` if the amount is a whole number, else `f"₹{amount:,.2f}"`.

### Step 3: Create helper function to normalize vendor names
- [x] Add a helper function `_normalize_vendor(vendor: str) -> str` that returns `" ".join(vendor.strip().upper().split())`.
- [x] This converts "Cafe  Aroma " to "CAFE AROMA".

### Step 4: Parse the claim's expense date
- [x] At the start of `decide_claim()`, parse `claim["expense_date"]` to a date object: `expense_date = date.fromisoformat(claim["expense_date"])`.

### Step 5: Build the duplicate detection set
- [x] Create an empty set: `earlier_set = set()`.
- [x] Loop through `earlier_claims`, and for each one:
  - Parse its expense_date string to a date object.
  - Normalize its vendor with `_normalize_vendor()`.
  - Add the tuple `(normalized_vendor, expense_date)` to the set.

### Step 6: Check FIN-001 meal limit
- [x] Get the employee's grade from `claim["grade"]`.
- [x] Look up the grade in `rules["meal_limit"]`.
- [x] If the grade is in the dict:
  - Get the limit.
  - Check if `claim["amount"] <= limit`.
  - Set `fin001_passed` to the result.
- [x] If the grade is not in the dict (empty string or unknown):
  - Set `fin001_passed = False`.
  - Set a flag that the grade has no limit.
- [x] Build the check dict:
  - `rule_id`: "FIN-001"
  - `name`: "Meal limit for grade"
  - `checked`: Format as "₹X against the grade Y limit of ₹Z" if grade has a limit, or "grade 'Y' has no limit on the rule card" if not.
  - `passed`: `fin001_passed`

### Step 7: Check FIN-003 deadline
- [x] Calculate the claim's age: `age_days = (today - expense_date).days`.
- [x] Get `max_age_days` from `rules["max_age_days"]`.
- [x] Check if `age_days <= max_age_days`.
- [x] Set `fin003_passed` to the result.
- [x] Build the check dict:
  - `rule_id`: "FIN-003"
  - `name`: "Claim age deadline"
  - `checked`: Format as "expense date YYYY-MM-DD is N days old (limit is M days)".
  - `passed`: `fin003_passed`

### Step 8: Check FIN-008 duplicate
- [x] Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`.
- [x] Check if `(normalized_vendor, expense_date)` is in `earlier_set`.
- [x] Set `fin008_passed` to `not is_duplicate`.
- [x] Build the check dict:
  - `rule_id`: "FIN-008"
  - `name`: "Duplicate detection"
  - `checked`: Format as "vendor 'X' on date YYYY-MM-DD" followed by "is a duplicate" or "is not a duplicate".
  - `passed`: `fin008_passed`

### Step 9: Collect all checks in order
- [x] Create a list: `checks = [fin001_check, fin003_check, fin008_check]`.

### Step 10: Decide based on check results
- [x] If `not fin008_passed` (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`.
- [x] Else if `not fin003_passed` (late), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`.
- [x] Else if `not fin001_passed` (over limit or no limit), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`.
- [x] Else all passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`.

### Step 11: Remove the NotImplementedError line
- [x] Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")`.

## Verification after coding
- [x] Run `uv run pytest tests/test_module4.py` and confirm all tests pass.
- [x] Run `uv run pytest` and confirm all earlier tests still pass.
- [x] Run `uv run check.py` and confirm all checks pass.
- [x] Test end-to-end with RC-14 and confirm automatic approval.

# Module 4 Requirements: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim based on three business rules. The decision must run in pure Python with no AI call, no file access, no database query, and no clock, so it cannot be fooled by malicious text on a receipt.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade from the rules dictionary. A claim exactly at the limit passes. One rupee over the limit goes to manager_review. If the grade has no limit in the rules, the claim goes to manager_review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2: Check claim age deadline (FIN-003)
The function calculates the claim's age as (today - expense_date).days, where today is the course date passed as an argument. Claims at most 30 days old pass. Claims 31 days old or older are refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, not as text strings.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3: Detect duplicates (FIN-008)
The function builds a set of (normalized_vendor, expense_date) pairs from earlier_claims once at the start. Vendor names are normalized by converting to uppercase and collapsing multiple spaces to single spaces: `" ".join(vendor.strip().upper().split())`. If the current claim's (vendor, date) pair is in the set, the claim is refused with decided_by "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR-4: Return the decision and checks
The function returns a dictionary with:
- `"decision"`: "approved", "refused", or "manager_review"
- `"decided_by"`: "AUTO-001" if approved, "FIN-008" or "FIN-003" if refused, "" if manager_review
- `"checks"`: a list of three check dictionaries in order: FIN-001, FIN-003, FIN-008

Each check has:
- `"rule_id"`: the rule identifier
- `"name"`: a short human-readable description
- `"checked"`: what was compared, in plain words with actual values
- `"passed"`: True or False

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

## Guardrails

### G-1: Manager review for uncertain cases
Anything not clearly fine goes to "manager_review" with decided_by "", never to "approved". This includes claims over the meal limit, claims from a grade with no limit on the rule card, or any unexpected condition.

**How enforced:** The function checks if the grade exists in rules["meal_limit"] and if the amount is at or under the limit. If either fails, decision is "manager_review".

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### G-2: Duplicate wins over late
If a claim fails both FIN-008 (duplicate) and FIN-003 (late), it is refused under FIN-008, the more serious reason. This prevents an attacker from hiding a duplicate by making it also late.

**How enforced:** The function checks all three rules and records the results, but returns "refused" with "FIN-008" if the duplicate check fails, regardless of the deadline check.

**Test:** `test_a_duplicate_wins_over_the_deadline`.

### G-3: Pure function, no side effects
The function makes no AI call, reads no file, queries no database, and reads no system clock. All inputs arrive as arguments. This makes the function impossible to fool with malicious text and easy to test.

**How enforced:** The function signature takes claim, rules, earlier_claims, and today as arguments. The function body contains no import of requests, no open(), no database connection, and no datetime.now().

**Test:** All tests in `test_module4.py` pass with no keys, no files, no database.

## Decision Logic Summary

1. Record all three checks: FIN-001, FIN-003, FIN-008.
2. If the duplicate check (FIN-008) fails, return "refused" with "FIN-008".
3. Else if the deadline check (FIN-003) fails, return "refused" with "FIN-003".
4. Else if the meal limit check (FIN-001) fails (over limit or no limit for grade), return "manager_review" with "".
5. Else all three pass, return "approved" with "AUTO-001".

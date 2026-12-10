# Requirements Verification Questions

## Question 1: What happens when duplicate check and deadline check both fail?
The docstring says "refused if a duplicate... else refused if past the deadline". One test (`test_a_duplicate_wins_over_the_deadline`) confirms that a duplicate takes precedence.

Options:
- A) Return "refused" with decided_by "FIN-008" (duplicate wins, as the test shows)
- B) Return "refused" with decided_by "FIN-003" (deadline wins)
- C) Return "manager_review" because two things are wrong
- D) Other (please describe)

**Recommended:** A — the test and docstring both say the duplicate check comes first and its refusal stands.

[Answer]: A. If a claim is both a duplicate and late, refuse it under FIN-008, the more serious reason. Record all three checks, but the decision uses the first failure, and FIN-008 wins over FIN-003. A

---

## Question 2: What should "checked" contain for each rule?
The test `test_each_check_says_what_was_compared` requires that each check has a "checked" field with what was compared. The claim_decision.py file shows examples like "category read from the receipt: meal".

Options:
- A) FIN-001: "₹X against limit of ₹Y for grade Z", FIN-003: "expense date YYYY-MM-DD is N days old (limit is 30 days)", FIN-008: "vendor 'X' on date YYYY-MM-DD against M earlier claims"
- B) FIN-001: "amount and meal limit", FIN-003: "expense date and deadline", FIN-008: "vendor and date pair"
- C) Copy the format claim_decision.py uses with rupee symbols and detailed comparisons
- D) Other (please describe)

**Recommended:** A — specific, testable, shows the actual values compared (similar to claim_decision.py's style).

[Answer]: A, with this format: What was compared, in plain words, with amounts as whole rupees with commas, for example '₹1,200 against the grade 3 limit of ₹2,500'. For FIN-003: 'expense date YYYY-MM-DD is N days old (limit is 30 days)'. For FIN-008: 'vendor "X" on date YYYY-MM-DD against M earlier claims'. 

---

## Question 3: Date comparison for the 30-day deadline
The rule is "at most max_age_days old passes (30 days passes, 31 fails)". The test shows expense_date "2026-11-09" on TODAY date(2026, 12, 9) passes, and "2026-11-08" fails.

Options:
- A) Calculate age as `(today - expense_date).days`, then compare `age <= max_age_days`
- B) Calculate age as `(today - expense_date).days`, then compare `age < max_age_days`
- C) Build a cutoff date and check `expense_date >= cutoff`
- D) Other (please describe)

**Recommended:** A — the test shows 30 days passes and 31 fails, which matches `<=`.

[Answer]: A. Today (the course date from APP_NOW) minus the expense date gives the age in days: 30 days passes, 31 fails and is refused under FIN-003. Calculate age as (today - expense_date).days, then compare age <= max_age_days. 

---

## Question 4: How should vendor normalization work for duplicate detection?
The rule says "Vendors match ignoring capitals and extra spaces". The test shows "Cafe  Aroma " (with trailing space and double space) matches "CAFE AROMA".

Options:
- A) Convert to uppercase and collapse multiple spaces to single spaces: `" ".join(vendor.strip().upper().split())`
- B) Convert to lowercase and strip leading/trailing spaces only: `vendor.strip().lower()`
- C) Remove all spaces and convert to uppercase: `vendor.replace(" ", "").upper()`
- D) Other (please describe)

**Recommended:** A — handles both the case difference and the extra spaces, matching the test exactly.

[Answer]: A. Change both names to capitals and remove extra spaces before comparing them: " ".join(vendor.strip().upper().split()). Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it. This is the data-structure answer for the interview: a set answers "have I seen this before?" in one step, while comparing against every earlier claim gets slower as claims pile up. 

---

## Question 5: What is the check "name" field?
The result includes each check with rule_id, name, checked, and passed. The claim_decision.py file shows examples like {"rule_id": "AUTO-001", "name": "A meal receipt", ...}.

Options:
- A) Short human-readable description: "Meal limit for grade", "Claim age deadline", "Duplicate detection"
- B) Copy the rule names from the rule card CSV if we were to read it
- C) Same as rule_id: "FIN-001", "FIN-003", "FIN-008"
- D) Other (please describe)

**Recommended:** A — consistent with claim_decision.py's style, human-readable for the desk interface.

[Answer]: A. Short human-readable description: "Meal limit for grade", "Claim age deadline", "Duplicate detection". 

---

## Question 6: Expense date format
The claim dict has expense_date as a string "YYYY-MM-DD". The docstring says "Compare dates as dates (datetime.date), never as text."

Options:
- A) Parse the string to date with `date.fromisoformat(claim["expense_date"])`
- B) Parse the string to date with `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- C) Assume it might already be a date object and handle both: `expense_date if isinstance(expense_date, date) else date.fromisoformat(expense_date)`
- D) Other (please describe)

**Recommended:** A — simple, handles the ISO format directly, and the tests pass string dates.

[Answer]: A. Parse the string to date with date.fromisoformat(claim["expense_date"]). The claim dict has expense_date as a string "YYYY-MM-DD", and earlier_claims from the database also have string dates. 

---

## Assumptions

1. **Empty grade is not in the meal_limit dict:** When grade is "" or not found in rules["meal_limit"], the claim goes to manager_review with decided_by "".

2. **Build the duplicate set once at the start:** Create a set of normalized (vendor, date) tuples from earlier_claims before checking the current claim, so the lookup is O(1).

3. **Check order matters for decided_by:** The three rules are checked in order (FIN-001, FIN-003, FIN-008), and each check is recorded. For the decision: if all pass, return "approved" with "AUTO-001". If a claim is both a duplicate and late, refuse it under FIN-008 (the more serious reason). If only late, refuse under FIN-003. If the meal limit check fails (or grade has no limit), return "manager_review" with "". A claim over the meal limit goes to manager_review, never to approval. A claim exactly at the limit passes; one rupee over goes to the manager.

4. **Earlier claims already have string dates:** The earlier_claims list from the database has expense_date as strings, so we parse them when building the duplicate set.

5. **Return structure is strict:** The result must have exactly {"decision": str, "decided_by": str, "checks": list}, where each check has {"rule_id": str, "name": str, "checked": str, "passed": bool}.

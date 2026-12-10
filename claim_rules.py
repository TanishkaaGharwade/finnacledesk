"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _rupees(amount: float) -> str:
    """Format rupees with commas, whole numbers without decimals."""
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase, collapse multiple spaces."""
    return " ".join(vendor.strip().upper().split())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 4: Parse the claim's expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 5: Build the duplicate detection set
    earlier_set = set()
    for earlier in earlier_claims:
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_vendor = _normalize_vendor(earlier["vendor"])
        earlier_set.add((earlier_vendor, earlier_date))
    
    # Step 6: Check FIN-001 meal limit
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = claim["amount"] <= limit
        checked_001 = f"{_rupees(claim['amount'])} against the grade {grade} limit of {_rupees(limit)}"
    else:
        fin001_passed = False
        checked_001 = f"grade '{grade}' has no limit on the rule card"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_001,
        "passed": fin001_passed
    }
    
    # Step 7: Check FIN-003 deadline
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    checked_003 = f"expense date {expense_date} is {age_days} days old (limit is {max_age_days} days)"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Claim age deadline",
        "checked": checked_003,
        "passed": fin003_passed
    }
    
    # Step 8: Check FIN-008 duplicate
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, expense_date) in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        checked_008 = f"vendor '{claim['vendor']}' on date {expense_date} is a duplicate"
    else:
        checked_008 = f"vendor '{claim['vendor']}' on date {expense_date} is not a duplicate"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate detection",
        "checked": checked_008,
        "passed": fin008_passed
    }
    
    # Step 9: Collect all checks in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Step 10: Decide based on check results
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}


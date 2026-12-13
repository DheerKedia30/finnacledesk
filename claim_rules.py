"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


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
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: uppercase, single spaces, stripped."""
        return " ".join(vendor.upper().split())

    def format_rupees(amount: float) -> str:
        """Format rupees with symbol and thousands separator."""
        return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"

    # Step 1: Parse the expense date from string to date object
    expense_date = date.fromisoformat(claim["expense_date"])

    # Step 2: Build the duplicate check set from earlier claims
    earlier_pairs = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }

    # Step 3: Check FIN-001 (meal limit)
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"{format_rupees(amount)} against limit of {format_rupees(limit)} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade {grade!r}: no limit found" if grade else "grade unknown"

    # Step 4: Check FIN-003 (deadline)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"{age_days} days old, deadline is {max_age_days} days"

    # Step 5: Check FIN-008 (duplicate)
    normalized_vendor = normalize_vendor(claim["vendor"])
    claim_pair = (normalized_vendor, claim["expense_date"])
    fin008_passed = claim_pair not in earlier_pairs
    fin008_checked = f"vendor {claim['vendor']!r} on {claim['expense_date']}: {'not a duplicate' if fin008_passed else 'duplicate found'}"

    # Build the checks list
    checks = [
        {"rule_id": "FIN-001", "name": "Meal limit", "checked": fin001_checked, "passed": fin001_passed},
        {"rule_id": "FIN-003", "name": "Deadline", "checked": fin003_checked, "passed": fin003_passed},
        {"rule_id": "FIN-008", "name": "Duplicate", "checked": fin008_checked, "passed": fin008_passed},
    ]

    # Step 6: Determine the decision based on priority
    if not fin008_passed:
        # Duplicate: highest priority refusal
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Past deadline: second priority refusal
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or unknown grade: manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three checks passed: approve
        decision = "approved"
        decided_by = "AUTO-001"

    # Step 7: Return the result
    return {"decision": decision, "decided_by": decided_by, "checks": checks}

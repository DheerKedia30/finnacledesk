# Module 4 Code Generation Plan

## Implementation Steps

### Step 1: Parse the expense date
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" format into a `datetime.date` object using `datetime.strptime()` or `date.fromisoformat()`
- [x] This allows date arithmetic for the deadline check

### Step 2: Build the duplicate check set
- [x] Create a helper function `normalize_vendor(vendor: str) -> str` that converts to uppercase, strips leading/trailing spaces, and collapses multiple spaces to single spaces using `" ".join(vendor.split())`
- [x] Build a set of `(normalized_vendor, expense_date)` tuples by iterating through `earlier_claims` once
- [x] This gives O(1) lookup for duplicate checking

### Step 3: Check FIN-001 (meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If grade is empty or not in the dict, the check fails (limit is unknown)
- [x] If limit exists, check passes when `claim["amount"] <= limit`
- [x] Record the check with rule_id "FIN-001", name "Meal limit", checked field describing the comparison (e.g., "₹2,500 against limit of ₹2,500 for grade 3"), and passed boolean

### Step 4: Check FIN-003 (deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check passes when age `<= rules["max_age_days"]`
- [x] Record the check with rule_id "FIN-003", name "Deadline", checked field describing the comparison (e.g., "31 days old, deadline is 30 days"), and passed boolean

### Step 5: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor using the helper function
- [x] Create the pair `(normalized_vendor, claim["expense_date"])`
- [x] Check passes when the pair is NOT in the earlier claims set
- [x] Record the check with rule_id "FIN-008", name "Duplicate", checked field describing what was looked up, and passed boolean

### Step 6: Determine the decision
- [x] If FIN-008 failed (duplicate found), decision is "refused", decided_by is "FIN-008"
- [x] Else if FIN-003 failed (past deadline), decision is "refused", decided_by is "FIN-003"
- [x] Else if FIN-001 failed or grade had no limit, decision is "manager_review", decided_by is ""
- [x] Else all three passed, decision is "approved", decided_by is "AUTO-001"
- [x] This implements the priority: duplicate wins over deadline, and anything unclear goes to manager review

### Step 7: Build and return the result dict
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] The checks list contains the three check dicts in order: FIN-001, FIN-003, FIN-008

### Step 8: Format the "checked" fields clearly
- [x] Use rupee symbol ₹ and thousands separators for amounts (e.g., `f"₹{amount:,.0f}"` for whole numbers)
- [x] Include relevant context in each checked field: the grade for FIN-001, the age in days for FIN-003, the vendor and date for FIN-008
- [x] Keep descriptions concise but informative for someone reviewing the decision

## Verification After Implementation

- [x] Read the completed code to verify all three checks are recorded regardless of pass/fail
- [x] Read the completed code to verify the priority logic (FIN-008 > FIN-003 > FIN-001 failure order)
- [x] Read the completed code to verify the normalize_vendor function handles the test case "Cafe  Aroma" matching "CAFE AROMA"

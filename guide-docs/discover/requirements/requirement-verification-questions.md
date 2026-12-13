# Module 4 Requirements Questions

## Question 1: Check order when multiple rules fail
If a claim fails both the duplicate check (FIN-008) and the deadline check (FIN-003), which decided_by should the result show?

A. The first check that fails in order (FIN-001, FIN-003, FIN-008)  
B. FIN-008 (duplicate) always wins over FIN-003 (deadline)  
C. FIN-003 (deadline) always wins over FIN-008 (duplicate)  
D. Other (please describe)

**Recommended:** B  
**Why:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this: when both fail, `decided_by` should be "FIN-008". This makes sense because duplicates are more serious (attempting to claim twice) than being late.

[Answer]: B

---

## Question 2: Vendor normalization details
When normalizing vendor names for duplicate checking (ignoring capitals and extra spaces), should we:

A. Convert to uppercase, collapse multiple spaces to one, strip leading/trailing spaces  
B. Convert to lowercase, collapse multiple spaces to one, strip leading/trailing spaces  
C. Remove all spaces entirely  
D. Other (please describe)

**Recommended:** A  
**Why:** The docstring example shows "Cafe  Aroma" matching "CAFE AROMA", suggesting uppercase conversion and space collapsing. This is the simplest approach that handles the test case.

[Answer]: A

---

## Question 3: Date comparison for the deadline
For the 30-day deadline, a claim dated 2026-11-09 with today as 2026-12-09 is exactly 30 days old and passes. Should the check be:

A. `(today - expense_date).days <= max_age_days`  
B. `(today - expense_date).days < max_age_days`  
C. Other (please describe)

**Recommended:** A  
**Why:** The test shows 30 days passes and 31 days fails, so the comparison is "at most 30 days" which is `<= 30`.

[Answer]: A

---

## Question 4: Checks list content
Each check dict should have `{"rule_id": ..., "name": ..., "checked": ..., "passed": ...}`. What should the "name" field contain?

A. A short rule name like "Meal limit", "Deadline", "Duplicate"  
B. The full rule title from the handbook  
C. A description of what the check does  
D. Other (please describe)

**Recommended:** A  
**Why:** The field is called "name" not "description", suggesting a short label. The test only checks that "checked" exists and is non-empty, so "name" can be brief.

[Answer]: A

---

## Question 5: Return structure when approved
When all three rules pass and the claim is approved, should decided_by be:

A. "AUTO-001" (the automatic approval rule)  
B. "FIN-001,FIN-003,FIN-008" (listing all passed rules)  
C. "" (empty, since no single rule caused the decision)  
D. Other (please describe)

**Recommended:** A  
**Why:** The test `test_a_claim_that_passes_all_three_rules_is_approved` expects `decided_by` to be "AUTO-001". This matches the docstring: "approved with decided_by AUTO-001".

[Answer]: A

---

## Assumptions

1. **Date parsing:** The expense_date in the claim dict is already a string in "YYYY-MM-DD" format, which we parse into a `datetime.date` object for comparison.

2. **Empty grade handling:** When the grade is an empty string or not in the meal_limit dict, we treat the limit as unknown and send to manager_review (not approval).

3. **Check order in result:** The checks list should contain the three checks in the order they were performed: FIN-001, FIN-003, FIN-008.

4. **Early exit on refusal:** Once a claim is refused (by FIN-003 or FIN-008), we still record all three checks but stop considering approval.

5. **Exact amount comparison:** Amounts are compared as floats directly; no rounding issues are expected from the test data.

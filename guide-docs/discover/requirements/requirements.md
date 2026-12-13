# Module 4 Requirements: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or sent for manager review using three business rules in pure Python. This keeps the decision logic safe from prompt injection: AI reads the receipt, but code makes the decision.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
Check that the claim amount is at or under the meal limit for the employee's grade. The limit comes from `rules["meal_limit"]`, a dict mapping grade strings like "1", "2", "3" to rupee amounts. If the grade is empty or has no limit in the dict, the function cannot approve (goes to manager review). If the amount is exactly at the limit, it passes; one rupee over fails.

**Test:** `test_exactly_at_the_meal_limit_passes` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verify the boundary. `test_the_limit_depends_on_the_grade` checks that different grades have different limits. `test_no_known_limit_for_the_grade_goes_to_the_manager` checks unknown grades.

### FR2: Deadline check (FIN-003)
Check that the expense is at most `rules["max_age_days"]` old (30 days in the rule card). Compare `today` (a `date` object) with the expense_date (a string "YYYY-MM-DD" that we parse into a `date`). An expense exactly 30 days old passes; 31 days fails. If this check fails, the claim is refused with `decided_by` "FIN-003".

**Test:** `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` verify the boundary.

### FR3: Duplicate check (FIN-008)
Check that no earlier claim from this employee has the same vendor and date. Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims` once at the start, then check the current claim's pair with a single lookup. Normalize vendors by converting to uppercase and collapsing runs of spaces to one space, with leading/trailing spaces stripped. "Cafe  Aroma" matches "CAFE AROMA". If this check fails, the claim is refused with `decided_by` "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008` checks the match. `test_same_vendor_on_another_day_is_not_a_duplicate` checks that only the pair matters.

### FR4: Decision priority
Check the rules in order: FIN-001, FIN-003, FIN-008. All three checks are recorded in the result. If FIN-008 and FIN-003 both fail, FIN-008 wins (duplicate is more serious). If all three pass, the claim is approved with `decided_by` "AUTO-001". If FIN-001 fails or the grade has no limit, the decision is "manager_review" with `decided_by` "".

**Test:** `test_a_duplicate_wins_over_the_deadline` checks the priority. `test_a_claim_that_passes_all_three_rules_is_approved` checks approval.

### FR5: Return structure
Return a dict with three keys:
- `"decision"`: "approved", "refused", or "manager_review"
- `"decided_by"`: "AUTO-001" for approved, "FIN-003" or "FIN-008" for refused, "" for manager review
- `"checks"`: a list of three dicts, one per rule in order, each with `{"rule_id": "FIN-001"/"FIN-003"/"FIN-008", "name": "Meal limit"/"Deadline"/"Duplicate", "checked": "<what was compared>", "passed": True/False}`

The "checked" field must describe what was compared (e.g., "₹2,600 against limit of ₹2,500 for grade 3").

**Test:** `test_each_check_says_what_was_compared` verifies every check has a non-empty "checked" and a boolean "passed".

## Guardrails

**G1: Pure function**  
`decide_claim()` makes no external calls: no AI, no files, no database, no system clock. Everything it needs arrives as arguments. This makes the decision testable and immune to prompt injection attacks.

**Enforced by:** Function signature takes all data as arguments. Code review and tests confirm no imports of network, file, or AI libraries inside the function.

**G2: Conservative on approval**  
Anything not clearly fine goes to "manager_review", never to "approved". Over the limit? Manager review. Unknown grade? Manager review. Only claims that pass all three checks are approved.

**Enforced by:** The logic structure: approval happens only in one branch where all checks pass. All other branches return "manager_review" or "refused".

**G3: Duplicate check efficiency**  
Build the set of earlier claim pairs once, so each lookup is O(1) regardless of how many earlier claims exist. This keeps the function fast even with employees who file hundreds of claims.

**Enforced by:** Code review confirms the set is built outside the main decision logic. Tests do not measure performance, but the structure is visible.

## How Requirements Are Tested

- **Unit tests:** `tests/test_module4.py` (locked) has 11 tests covering each rule, boundary cases, priority, and the return structure. All must pass.
- **Integration test:** File RC-14 as E012 through the chat page (via `ask.py`), which calls the full flow including `decide_claim()`. Must result in "Approved automatically (AUTO-001)".
- **Regression:** `uv run pytest` must pass all earlier modules' tests (Modules 1–3).
- **Code quality:** `uv run check.py` runs linters and type checks. All lines must pass.

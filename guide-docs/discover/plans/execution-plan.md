# Module 4 Execution Plan

## Summary
Fill in the `decide_claim()` function in `claim_rules.py` with the three-rule decision logic. No other files change. This is one unit of work.

## Files to Change

### `claim_rules.py`
**What:** Replace the `raise NotImplementedError` with the full implementation of `decide_claim()`.

**Why:** This is the deliverable for Module 4. The function signature and docstring are already in place.

**How:**
1. Parse the expense_date string into a `datetime.date` object
2. Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for O(1) duplicate lookup
3. Check FIN-001: amount <= meal_limit for the grade (if grade exists in the dict)
4. Check FIN-003: (today - expense_date).days <= max_age_days
5. Check FIN-008: (normalized_vendor, expense_date) not in the earlier claims set
6. Build the checks list with three entries, each recording rule_id, name, what was compared, and passed
7. Determine decision and decided_by based on which checks passed
8. Return the dict with decision, decided_by, and checks

**Lines changed:** Approximately 60-80 lines (the function body)

## Tests to Write

None. The locked tests in `tests/test_module4.py` are comprehensive and cover:
- All three rules with passing and failing cases
- Boundary cases (exactly at limit, exactly 30 days old)
- Priority (duplicate wins over deadline)
- Different grades with different limits
- Unknown grades
- Return structure validation

If I want to add extra tests for my own verification, I'll create a new file like `tests/test_module4_extra.py`, but the locked tests are sufficient.

## Tests to Run

1. `uv run pytest tests/test_module4.py` - must pass all 11 tests
2. `uv run pytest` - must pass all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` - integration test through the chat flow, must show "Approved automatically (AUTO-001)"
4. `uv run check.py` - linters and type checks, all lines must pass

## What I Will Not Do

- Change any given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or `tests/test_module4.py`
- Add new rules or checks beyond FIN-001, FIN-003, FIN-008
- Add configuration files or external dependencies
- Write documentation beyond code comments (the docstring is already complete)
- Optimize beyond the required set-based duplicate check (no premature optimization)

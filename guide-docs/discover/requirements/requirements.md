# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims from the CSV data. The tool enforces privacy by reading who is asking from the system metadata, never from the AI model's arguments, so an employee can never see another employee's claims.

## Functional Requirements

**FR1: Return claims for the authenticated employee**
- The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`.
- It filters `data/expense_claims.csv` to return only rows where `employee_id` matches the asker_id.
- Returns claims sorted by `submitted_on` date, newest first.
- Returns an empty list `[]` if the employee has no claims or if the employee ID is not in the data.

**FR2: Return exactly 8 fields per claim**
- Each claim includes: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on.
- Amounts are numeric values (integers) representing rupees.
- Dates are strings in YYYY-MM-DD format.
- The `decided_by` field from the CSV is excluded from the output.

**FR3: Accept no input from the model**
- The tool has zero parameters, enforced by a Pydantic model with no fields.
- This prevents the AI model from requesting another employee's claims.

**FR4: Provide clear errors for system failures**
- If `asker_id` is missing from the request metadata, raise an error that says the asker is missing.
- If the CSV file is missing or unreadable, raise an error with a clear message.

**FR5: Log to stderr only**
- All logging uses Python's logging library, which outputs to stderr by default.
- No `print()` statements, as stdout is reserved for MCP protocol communication.

## Guardrails

**G1: Privacy enforcement at the system level**
- The tool **must never** read employee_id from its arguments. The asker_id comes only from `ctx.request_context.meta`, which the desk sets and the model never sees.
- **How enforced:** The Pydantic input model has no fields, so the tool signature accepts no arguments. The test `test_the_tool_takes_no_inputs` verifies this by checking the tool's inputSchema has no properties.

**G2: Fail securely when asker is unknown**
- If no asker_id is in the request metadata, the tool **must** raise an error, not return all claims or guess an ID.
- **How enforced:** The code checks `asker_id is None` and raises a descriptive error. The test `test_a_call_with_no_asker_is_refused` verifies the tool returns an error result.

**G3: No data leakage through errors**
- Error messages describe the problem (e.g., "asker missing") but do not leak other employees' claim data.
- **How enforced:** Code review during implementation. Errors contain only system-level messages, never filtered or partial claim data.

## Testing Plan

**T1: Tool exists** - `test_the_tool_exists` verifies the MCP server lists `get_my_expense_claims` in its tools.

**T2: Privacy** - `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies it returns only EXP-0033 (E017's claim), not any other employee's claims.

**T3: Sorting** - `test_claims_come_newest_first` calls the tool as E012 (who has 2 claims) and verifies they come in order: EXP-0031 (submitted 2026-12-02), then EXP-0027 (submitted 2026-11-21).

**T4: Field structure** - `test_each_claim_has_the_described_fields` verifies each claim has the 8 required fields and dates are in YYYY-MM-DD format.

**T5: No inputs** - `test_the_tool_takes_no_inputs` reads the tool's inputSchema and verifies it has no properties.

**T6: Missing asker** - `test_a_call_with_no_asker_is_refused` calls the tool without setting `meta.asker_id` and verifies it returns an error mentioning "asker".

**T7: Unknown employee** - `test_an_unknown_employee_gets_no_claims` calls the tool as E999 (who doesn't exist) and verifies it returns an empty list.

**T8: Integration check** - `uv run tools_check.py --as E017` and `--as E012` manually verify the tool returns the correct claims through the full MCP runtime.

**T9: System health** - `uv run check.py` verifies all existing functionality still works.

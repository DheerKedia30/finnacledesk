# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where all tools are defined. The new tool follows the same pattern as `search_handbook`.

**Changes:**
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero parameters)
- Add a helper function `read_expense_claims(asker_id: str)` that:
  - Reads `data/expense_claims.csv`
  - Filters rows where `employee_id` matches the asker_id
  - Sorts by `submitted_on` date, newest first
  - Returns list of claim dictionaries with 8 fields each
  - Converts amount to int
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes only `ctx: Context` as parameter
  - Reads asker_id using `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises error if asker_id is None
  - Calls `read_expense_claims(asker_id)`
  - Returns JSON string
  - Has a detailed docstring for the AI model describing the return format

## Tests to Write

No new test files needed. The module uses the existing locked tests in `tests/test_module3a.py`.

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - All 7 tests must pass
2. `uv run tools_check.py --as E017` - Should list only EXP-0033
3. `uv run tools_check.py --as E012` - Should list EXP-0031 and EXP-0027
4. `uv run check.py` - All checks must pass

## What We Will Not Do

- **Not changing** `mcp_runtime.py` - Already handles passing asker_id in meta
- **Not changing** `handler.py` - The agent that calls this tool comes in module 3b
- **Not changing** any test files - `tests/test_module3a.py` is locked
- **Not adding** pagination - All claims fit in one response (assumption)
- **Not adding** filtering or search parameters - The tool returns all of the asker's claims, nothing more
- **Not validating** employee_id against `employees.csv` - Just filter claims and return empty list if no match
- **Not adding** caching - Each call reads the CSV fresh (can optimize later if needed)

## Work Estimate

This is one small unit of work: add one tool function with its helper and input model to one file. Estimated at 50-70 lines of code including docstring.

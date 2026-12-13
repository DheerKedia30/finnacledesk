# Code Generation Plan - Module 3a

## Steps

### 1. Add imports for CSV handling
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py`
- [x] Add `from pathlib import Path` for file path handling

### 2. Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` class that extends `BaseModel`
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the model cannot name an employee."
- [x] Ensure the class body has only `pass` (no fields defined)

### 3. Create the CSV reading helper function
- [x] Define `read_expense_claims(asker_id: str) -> list[dict]` function
- [x] Add docstring explaining it reads and filters expense_claims.csv for the given employee
- [x] Build the file path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Check if the file exists; if not, raise `FileNotFoundError` with clear message
- [x] Open the CSV file with UTF-8 encoding using `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] For each matching row, build a claim dict with exactly 8 fields:
  - claim_id (string)
  - employee_id (string)
  - expense_date (string, already YYYY-MM-DD)
  - vendor (string)
  - category (string)
  - amount (convert to int: `int(row["amount"])`)
  - status (string)
  - submitted_on (string, already YYYY-MM-DD)
- [x] Sort the claims list by `submitted_on` in reverse order (newest first)
- [x] Return the sorted list

### 4. Create the MCP tool function
- [x] Add the `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str`
- [x] Add comprehensive docstring for the AI model that includes:
  - Purpose: "Retrieve the expense claims of the employee who is asking"
  - Input: "No input required. The desk identifies who is asking."
  - Return format: "JSON list of claim objects, newest first"
  - Fields: List all 8 fields with types (claim_id string, employee_id string, expense_date YYYY-MM-DD, vendor string, category string, amount in rupees as integer, status string, submitted_on YYYY-MM-DD)
  - Example snippet showing the structure
- [x] Extract asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if asker_id is None; if so, raise `ValueError("No asker_id in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call `claims = read_expense_claims(asker_id)`
- [x] Return `json.dumps(claims, ensure_ascii=False)`

### 5. Verify no stdout usage
- [x] Search the new code for any `print()` statements - there should be none
- [x] Confirm all logging uses the `logger` object

### 6. Run tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify all checks pass

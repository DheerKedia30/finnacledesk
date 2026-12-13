"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the model cannot name an employee."""
    pass


def read_expense_claims(asker_id: str) -> list[dict]:
    """Read and filter expense_claims.csv to return only the claims of the given employee.
    
    Returns claims sorted by submitted_on date, newest first.
    """
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    if not csv_path.exists():
        raise FileNotFoundError(f"Expense claims data file not found: {csv_path}")
    
    claims = []
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                claim = {
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": int(row["amount"]),
                    "status": row["status"],
                    "submitted_on": row["submitted_on"],
                }
                claims.append(claim)
    
    # Sort by submitted_on, newest first (reverse chronological)
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return claims


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Retrieve all expense claims submitted by the employee who is asking.
    
    This tool returns the complete history of expense claims for the authenticated employee.
    The desk automatically identifies who is asking - the AI model provides no input.
    
    **Input:** None. This tool takes no parameters. The employee is identified by the system.
    
    **Returns:** A JSON array of expense claim objects, sorted by submission date (newest first).
    
    **Each claim object contains these fields:**
    - claim_id (string): Unique claim identifier, format "EXP-NNNN", e.g. "EXP-0033"
    - employee_id (string): Employee identifier, format "ENNNN", e.g. "E017"
    - expense_date (string): Date of the expense in YYYY-MM-DD format, e.g. "2026-12-07"
    - vendor (string): Name of the vendor or merchant, e.g. "The Bay Leaf"
    - category (string): Expense category, e.g. "meal", "local_conveyance", "client_entertainment"
    - amount (integer): Expense amount in rupees (₹), e.g. 4200 means ₹4,200
    - status (string): Current claim status, e.g. "pending", "approved", "rejected"
    - submitted_on (string): Submission date in YYYY-MM-DD format, e.g. "2026-12-08"
    
    **Example response structure:**
    ```json
    [
      {
        "claim_id": "EXP-0033",
        "employee_id": "E017",
        "expense_date": "2026-12-07",
        "vendor": "The Bay Leaf",
        "category": "client_entertainment",
        "amount": 4200,
        "status": "pending",
        "submitted_on": "2026-12-08"
      }
    ]
    ```
    
    **Empty result:** If the employee has no claims, returns an empty array: `[]`
    
    **Privacy:** This tool only returns claims belonging to the authenticated employee.
    It is impossible to retrieve another employee's claims through this tool.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    
    if asker_id is None:
        raise ValueError("No asker_id in request metadata. Cannot determine who is asking.")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    claims = read_expense_claims(asker_id)
    return json.dumps(claims, ensure_ascii=False)


"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

import pandas as pd
from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")

# Load expense claims once at module startup
EXPENSE_CLAIMS = pd.read_csv("data/expense_claims.csv")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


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


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of the asker's expense claims, newest first
    (by expense_date). Each claim includes:
    - claim_id (string, e.g. "EXP-0033")
    - employee_id (string, e.g. "E017")
    - expense_date (string in YYYY-MM-DD format, e.g. "2026-12-07")
    - vendor (string)
    - category (string)
    - amount (integer, in rupees)
    - status (string, e.g. "pending", "approved")
    - decided_by (string, empty if pending)
    - submitted_on (string in YYYY-MM-DD format)
    
    The asker sees only their own claims.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise RuntimeError("No asker in request")
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    my_claims = EXPENSE_CLAIMS[EXPENSE_CLAIMS["employee_id"] == asker_id]
    my_claims = my_claims.sort_values("expense_date", ascending=False)
    my_claims = my_claims.fillna("")  # Replace NaN with empty string
    claims_list = my_claims.to_dict("records")
    return json.dumps(claims_list, ensure_ascii=False)

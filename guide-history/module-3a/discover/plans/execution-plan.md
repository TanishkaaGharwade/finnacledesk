# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `pandas` to read the CSV file
- Load `data/expense_claims.csv` at module startup (outside the tool function, so it loads once per MCP server process)
- Create an empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- Define the tool function `get_my_expense_claims(ctx: Context)` with the `@mcp.tool()` decorator
- Inside the tool:
  - Read `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raise `RuntimeError` if `asker_id` is None
  - Filter the claims DataFrame where `employee_id == asker_id`
  - Sort by `expense_date` descending (newest first)
  - Convert to list of dictionaries with `to_dict('records')`
  - Return as JSON string with `json.dumps()`

**Why only this file:** The MCP server is where tools live. The existing `mcp_runtime.py` already passes `asker_id` in `_meta`, and the tests are locked.

## Tests to Write

No new test files needed. The module provides complete tests in `tests/test_module3a.py` (locked).

## Tests to Run

1. **`uv run pytest tests/test_module3a.py`** - Runs all 7 unit tests covering the tool's behavior
2. **`uv run tools_check.py --as E017`** - Calls the tool as employee E017, should list only EXP-0033
3. **`uv run tools_check.py --as E012`** - Calls the tool as employee E012, should list EXP-0031 and EXP-0027
4. **`uv run check.py`** - Linting and type checking

## What We Will Not Do

- Change `mcp_runtime.py`, `handler.py`, or any other existing files
- Modify `tests/test_module3a.py` (it's locked)
- Add caching or database connections (the CSV is small and loads once per session)
- Create a custom exception type (using `RuntimeError` is sufficient)
- Add the tool to the chat agent yet (that's Module 3b)

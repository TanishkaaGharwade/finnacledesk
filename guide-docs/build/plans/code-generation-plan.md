# Code Generation Plan - Module 3a

## Step 1: Import pandas at the top of server.py
- [x] Add `import pandas as pd` after the existing imports

**Why:** We need pandas to read and filter the CSV file efficiently.

---

## Step 2: Load expense claims CSV at module level
- [x] After the logger definition and before the `asker_id_from()` function, add:
  ```python
  EXPENSE_CLAIMS = pd.read_csv("data/expense_claims.csv")
  ```

**Why:** Loading at module level (not inside the tool function) means it loads once when the MCP server starts, making each tool call faster. The desk creates a fresh MCP server process for each message anyway, so "once at startup" is appropriate.

---

## Step 3: Create empty Pydantic input model
- [x] After the `SearchHandbookInput` class, add:
  ```python
  class GetMyExpenseClaimsInput(BaseModel):
      """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
      pass
  ```

**Why:** This validates that the AI model sends no arguments. If the model tries to pass an employee_id or any other parameter, Pydantic will reject it.

---

## Step 4: Define the tool function with decorator
- [x] After the comment "# Module 3a: add the get_my_expense_claims tool below this line.", add the function signature:
  ```python
  @mcp.tool()
  def get_my_expense_claims(ctx: Context) -> str:
  ```

**Why:** The `@mcp.tool()` decorator registers this function as an MCP tool. The AI model will see it in the tool list. It takes only `ctx` (the context), no other parameters.

---

## Step 5: Write the tool's docstring
- [x] Add a docstring describing what the AI model needs to know:
  ```python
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
  ```

**Why:** The AI model reads this description to understand when to call the tool and what format the data comes back in. We specify every field and its format so the model can parse the JSON correctly.

---

## Step 6: Read and validate asker_id
- [x] Inside the function, add:
  ```python
  asker_id = getattr(ctx.request_context.meta, "asker_id", None)
  if asker_id is None:
      raise RuntimeError("No asker in request")
  logger.info("get_my_expense_claims called by %s", asker_id)
  ```

**Why:** This is the security guardrail. The desk puts the employee ID in `_meta`, which the AI model never sees. If there's no asker_id (meaning the desk didn't set it up correctly), we fail immediately with a clear error. We log who is asking for audit purposes, using stderr so it doesn't break the MCP protocol.

---

## Step 7: Filter claims by employee_id
- [x] Add:
  ```python
  my_claims = EXPENSE_CLAIMS[EXPENSE_CLAIMS["employee_id"] == asker_id]
  ```

**Why:** This is where we enforce privacy. Only rows matching the asker's employee_id are kept. Even if the AI model is somehow compromised, it can't see other employees' data because the filtering happens in Python, not in the model's arguments.

---

## Step 8: Sort by expense_date descending
- [x] Add:
  ```python
  my_claims = my_claims.sort_values("expense_date", ascending=False)
  ```

**Why:** The requirement says newest first, meaning the most recent expense_date comes first. `ascending=False` gives us descending order.

---

## Step 9: Convert to list of dictionaries and return as JSON
- [x] Add:
  ```python
  claims_list = my_claims.to_dict("records")
  return json.dumps(claims_list, ensure_ascii=False)
  ```

**Why:** `to_dict("records")` converts the DataFrame to a list of dictionaries (one dict per claim). `json.dumps()` converts it to a JSON string that the MCP protocol can return. `ensure_ascii=False` preserves any Unicode characters in vendor names.

---

## Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 appear in that order
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These four commands prove the tool works correctly and meets all requirements.

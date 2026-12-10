# Requirements - Module 3a: get_my_expense_claims tool

## Goal

Add a secure tool to the MCP server that returns an employee's own expense claims. The tool must enforce data privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

**FR1: Return only the asker's claims**
The tool returns all expense claims where `employee_id` matches the asker, sorted newest first (by `expense_date` descending). An employee with no claims gets an empty list.

*Test:* Call the tool as E017 and verify the result contains only EXP-0033. Call as E012 and verify the result contains EXP-0031 and EXP-0027 in that order.

**FR2: Return complete claim data as JSON**
Each claim includes: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format. Amounts are integers in rupees. Empty fields (like `decided_by` for pending claims) are empty strings.

*Test:* Call the tool as E017 and verify the returned claim has all eight fields, with `expense_date` as "2026-12-07" (string).

**FR3: No inputs accepted**
The tool declares no input parameters. The Pydantic input model has no fields, so the AI model has no way to specify an employee ID in the tool's arguments.

*Test:* Use `session.list_tools()` to read the tool's `inputSchema` and verify it has no properties.

**FR4: Identify the asker from request metadata**
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr()`, never from the tool's arguments. If `asker_id` is missing, the tool raises a `RuntimeError` with a message containing "asker".

*Test:* Call the tool with no `asker_id` in `_meta` and verify it returns an error with "asker" in the message.

## Guardrails

**G1: Asker ID comes from the system, never the model**
The AI model writes a tool's arguments, so it must have no way to name an employee. The tool gets who is asking from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets. The model never sees this field.

*Enforcement:* The Pydantic input model accepts zero fields. The tool reads the asker with `getattr(ctx.request_context.meta, "asker_id", None)` and raises an error if it's None.

*Test:* The input schema test (FR3) and the missing-asker test (FR4) together prove the guardrail holds.

**G2: No cross-employee data leakage**
The tool filters claims by exact match on `employee_id`. An employee gets only their own rows from `expense_claims.csv`, even if the AI model is compromised or the prompt is manipulated.

*Enforcement:* Python code filters the DataFrame with `df[df["employee_id"] == asker_id]` before returning any data.

*Test:* The E017 and E012 tests (FR1) verify that each employee sees only their own claims. The E999 test (a non-existent employee) verifies that no data leaks when there's no match.

## How Requirements Are Tested

1. **Unit tests in `tests/test_module3a.py`** cover FR1, FR2, FR3, FR4 and both guardrails.
2. **Manual check with `tools_check.py --as E017`** verifies FR1 and G2 in a real session: only EXP-0033 appears.
3. **Manual check with `tools_check.py --as E012`** verifies FR1 sorting: EXP-0031 comes before EXP-0027.
4. **`uv run check.py`** runs linting and type checks to catch code issues.

All four success criteria from the module prompt must pass with real output before the module is complete.

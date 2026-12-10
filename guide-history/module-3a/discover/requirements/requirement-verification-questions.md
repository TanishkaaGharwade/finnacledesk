# Requirement Verification Questions - Module 3a

Before I write the requirements, I want to confirm a few design choices with you.

---

## Question 1: Error handling when asker_id is missing
When a call comes in with no `asker_id` in the request's `_meta`, what error should the tool raise?

**Options:**
- A. `ValueError` with message "asker_id is required"
- B. `RuntimeError` with message "No asker in request"  ← **Recommended**
- C. Custom exception type like `MissingAskerError`
- D. Other (please describe)

**Why I recommend B:** The test expects an error message containing "asker", and `RuntimeError` is appropriate for a system-level problem (the desk didn't set up the request correctly). We keep it simple without adding new exception types.

[Answer]: B - Approved

---

## Question 2: Reading expense claims data
How should the tool read `data/expense_claims.csv`?

**Options:**
- A. Read and parse the CSV each time the tool is called
- B. Load the CSV once at module startup and cache it in memory  ← **Recommended**
- C. Use a database connection
- D. Other (please describe)

**Why I recommend B:** The data is small (a few rows), and loading it once at startup makes the tool faster. The desk runs the MCP server as a separate process for each message anyway, so "startup" means "once per message session."

[Answer]: A - Read and parse the CSV each time the tool is called

---

## Question 3: Date field format in returned JSON
The expense_date and submitted_on fields in the CSV are already in YYYY-MM-DD format. Should the tool:

**Options:**
- A. Return them exactly as they appear in the CSV (strings in YYYY-MM-DD format)  ← **Recommended**
- B. Parse them to datetime objects, then format back to YYYY-MM-DD
- C. Return them as ISO 8601 timestamps with time (YYYY-MM-DDTHH:MM:SSZ)
- D. Other (please describe)

**Why I recommend A:** The CSV already has the right format, and the test expects "2026-12-07" as a string. No need to convert.

[Answer]: A - Approved

---

## Question 4: Handling decided_by field
The `decided_by` field in the CSV can be empty (for pending claims). Should the tool:

**Options:**
- A. Return empty string "" when the field is empty  ← **Recommended**
- B. Return `null` / `None` when the field is empty
- C. Omit the field entirely from the JSON for pending claims
- D. Other (please describe)

**Why I recommend A:** Keeping the structure consistent (all claims have all fields) makes it easier for the AI model to work with. An empty string clearly means "no decision yet."

[Answer]: A - Approved

---

## Question 5: Amount field format
The amount field in the CSV contains numbers like 650, 900, 4200. Should they be:

**Options:**
- A. Returned as integers (650, 900, 4200)  ← **Recommended**
- B. Returned as floats (650.0, 900.0, 4200.0)
- C. Returned as strings with currency symbol ("₹650", "₹4200")
- D. Other (please describe)

**Why I recommend A:** The CSV contains whole numbers with no decimals, and the tool description will say "amounts in rupees" so the AI model knows the unit. Keep the data as integers for simplicity.

[Answer]: A - Approved

---

## Assumptions I'm making

1. **CSV structure is stable:** The columns in `expense_claims.csv` match the test expectations and won't change during this module.

2. **Empty results are valid:** An employee with no claims (like E999 in the test) should get an empty list `[]`, not an error.

3. **No validation of employee_id format:** The tool won't check if the asker_id looks like a valid employee ID (E012, E017, etc.). It just filters by exact match.

4. **Standard error for logging:** I'll use Python's `logging` library with `logger = logging.getLogger(__name__)`, which writes to stderr by default, following the pattern already in `server.py`.

5. **The Pydantic model for no inputs:** I'll create an empty Pydantic model like `class GetMyExpenseClaimsInput(BaseModel): pass` to validate that the tool receives no arguments.

---

Please fill in your answers above, and let me know if any of these assumptions are wrong or if you have questions about them.

# Requirement Verification Questions - Module 3a

## Questions

### 1. CSV Data Loading
**Question:** How should the tool load and parse the expense_claims.csv file?

**Options:**
A. Use Python's built-in `csv` module to read the file
B. Use pandas to load and filter the data
C. Load the file once at server startup and cache it in memory
D. Other (please describe)

**Recommended:** A - Use Python's built-in `csv` module

**Why:** The csv module is part of the standard library, keeps dependencies minimal, and is sufficient for this small dataset. Loading fresh on each call ensures data is current if the file changes.

[Answer]: A

---

### 2. Date Sorting for "Newest First"
**Question:** Which date field should determine the order when returning claims "newest first"?

**Options:**
A. expense_date (when the expense occurred)
B. submitted_on (when the claim was submitted)
C. Either - doesn't matter for this module
D. Other (please describe)

**Recommended:** B - submitted_on

**Why:** "Newest first" in a claims context typically means most recently submitted, as that's what an employee tracks. The test data confirms submitted_on exists for all claims.

[Answer]: B

---

### 3. Field Types in JSON Response
**Question:** Should numeric amounts be returned as numbers or strings in the JSON?

**Options:**
A. Return as numbers (e.g., 4200)
B. Return as strings (e.g., "4200")
C. Return as formatted strings with currency (e.g., "₹4,200")
D. Other (please describe)

**Recommended:** A - Return as numbers

**Why:** JSON numbers are easier for the AI model to reason about and compare. The description will state "amounts in rupees" so the model knows the currency.

[Answer]: A

---

### 4. Missing Employee in CSV
**Question:** What should happen if the asker_id is not found in employees.csv?

**Options:**
A. Raise an error saying the employee is unknown
B. Return an empty list (no claims)
C. Check only expense_claims.csv, ignore employees.csv
D. Other (please describe)

**Recommended:** B - Return an empty list

**Why:** The test `test_an_unknown_employee_gets_no_claims()` expects an empty list for E999. This is safer than an error and matches the test's expectation.

[Answer]: B

---

### 5. File Path Resolution
**Question:** How should the tool find data/expense_claims.csv relative to where the server runs?

**Options:**
A. Use Path(__file__).parent.parent / "data" / "expense_claims.csv"
B. Use a fixed path from project root
C. Use an environment variable for the data folder
D. Other (please describe)

**Recommended:** A - Relative to the server file

**Why:** This works whether the server runs from the project root or via `python -m finnacle_mcp_server`. It's the same pattern handbook_search likely uses.

[Answer]: A

---

### 6. Empty Input Validation
**Question:** Should the Pydantic input model be an empty BaseModel, or should we validate that arguments is literally empty?

**Options:**
A. class GetMyExpenseClaimsInput(BaseModel): pass (no fields)
B. Explicitly check len(arguments) == 0
C. Both - Pydantic model and runtime check
D. Other (please describe)

**Recommended:** A - Empty Pydantic model

**Why:** FastMCP's type annotation system will enforce this through the schema, and the test `test_the_tool_takes_no_inputs()` checks the inputSchema has no properties.

[Answer]: A

---

## Assumptions

1. **CSV format is fixed:** The columns in expense_claims.csv match the test expectations (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

2. **All claims have required fields:** Every row in the CSV has values for all fields that will be in the JSON output.

3. **Date format in CSV is YYYY-MM-DD:** The dates are already in the format expected in the JSON output.

4. **Amount is numeric in CSV:** The amount column contains plain numbers (possibly as strings) that can be converted to integers or floats.

5. **File always exists:** data/expense_claims.csv exists and is readable when the tool runs.

6. **No concurrent writes:** The CSV file won't be written to while the tool reads it.

7. **UTF-8 encoding:** The CSV files use UTF-8 encoding.

8. **Status field included:** All claim fields from the CSV, including status and decided_by, should be in the JSON response (as the test checks for 8 specific fields).

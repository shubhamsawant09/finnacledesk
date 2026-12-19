# Code Generation Plan - Module 3a

## Steps

### 1. Add the Pydantic Input Model
- [x] After the `SearchHandbookInput` class, add `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] Add a docstring: "The checked input of get_my_expense_claims. No fields: the model cannot specify an employee."

### 2. Add the Tool Function Signature
- [x] Below the comment "# Module 3a: add the get_my_expense_claims tool below this line."
- [x] Add `@mcp.tool()` decorator
- [x] Define `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add the tool's docstring describing what it returns, the 8 fields and their formats, and that it takes no input

### 3. Get and Validate the Asker
- [x] Call `asker_id_from(ctx)` to get who is asking
- [x] If the result is `None`, raise `ValueError("Missing asker: this tool requires asker_id in the request meta")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

### 4. Read and Parse the CSV
- [x] Import `csv` at the top of the file
- [x] Import `Path` from `pathlib` at the top of the file
- [x] Calculate the file path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with UTF-8 encoding and use `csv.DictReader` to read rows

### 5. Filter and Sort Claims
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list
- [x] Sort the list by `row["submitted_on"]` in descending order (newest first)

### 6. Format the Response
- [x] For each row, create a dictionary with all 8 fields: claim_id, employee_id, expense_date, vendor, category, amount (converted to int), status, decided_by, submitted_on
- [x] Return the list as JSON using `json.dumps(claims, ensure_ascii=False)`

### 7. Verify No Print Statements
- [x] Check that the tool uses only `logger.info()` or `logger.error()`, never `print()`
- [x] Confirm all output goes through the return statement or logging

## Checklist Before Moving to Test Run

Before marking this stage done, verify:
- [x] The asker is read with `getattr(ctx.request_context.meta, "asker_id", None)` (via `asker_id_from()`)
- [x] The Pydantic model has no fields
- [x] The tool's docstring describes the 8 fields, date format YYYY-MM-DD, amounts in rupees, and no input
- [x] No `print()` statements exist in the new code
- [x] The `mcp` version in `pyproject.toml` is still 1.30.0

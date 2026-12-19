# Execution Plan - Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool. The new code will:
- Define an empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- Declare `@mcp.tool()` decorator
- Create the tool function `get_my_expense_claims(ctx: Context)` with no other parameters
- Inside the function:
  - Call `asker_id_from(ctx)` to get who is asking
  - If no asker, raise an error with a message about missing asker
  - Log the call to standard error using `logger.info()`
  - Open and read `data/expense_claims.csv` using the csv module
  - Filter rows where `employee_id` matches the asker
  - Sort by `submitted_on` date, newest first
  - Convert each row to a dictionary with amount as an integer
  - Return as JSON using `json.dumps()`

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already contains all the tests this module needs:
- Tool exists in the MCP server's tool list
- Returns only the asker's own claims
- Returns claims newest first
- Each claim has the 8 expected fields
- Tool takes no inputs (empty schema)
- Calls with no asker are refused
- Unknown employees get an empty list

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - all tests must pass
2. `uv run tools_check.py --as E017` - verify only EXP-0033 is returned
3. `uv run tools_check.py --as E012` - verify only E012's claims are returned
4. `uv run check.py` - verify all existing checks still pass

## What We Will NOT Do

- Not changing `mcp_runtime.py`, `tests/test_module3a.py`, or any data files (they are given and work)
- Not adding authentication or authorization beyond the asker_id check (out of scope)
- Not adding claim creation, update, or deletion features (this module is read-only)
- Not adding filtering, search, or pagination (defer to part 3b when the agent uses this tool)
- Not validating CSV data quality or handling malformed rows (assume data is clean)
- Not adding caching or performance optimization (the dataset is small)

# Requirements - Module 3a: get_my_expense_claims tool

## Goal

Add a secure MCP tool that returns an employee's own expense claims. The tool enforces the critical security rule: an employee can only see their own claims, never another employee's data.

## Functional Requirements

### FR1: Personal Claims Retrieval
The tool returns all expense claims belonging to the employee who is asking, ordered newest first by submission date. Each claim includes: claim_id, employee_id, expense_date, vendor, category, amount (as a number in rupees), status, decided_by, and submitted_on (as YYYY-MM-DD).

**Test:** Call the tool as E017 and verify it returns only EXP-0033. Call as E012 and verify it returns EXP-0031 and EXP-0027 in that order.

### FR2: Zero-Input Design
The tool accepts no inputs. The model cannot specify an employee ID in the arguments. This ensures the model has no way to request another employee's data.

**Test:** Inspect the tool's JSON schema and verify the `properties` object is empty or absent.

### FR3: Asker from System Context
The tool reads who is asking from `ctx.request_context.meta.asker_id`, which the desk sets in `mcp_runtime.py`. The AI model never sees or controls this value.

**Test:** Read the tool's code and verify it uses `getattr(ctx.request_context.meta, "asker_id", None)`.

### FR4: Missing Asker Rejection
If the request has no asker_id in meta, the tool raises an error that states the asker is missing. The tool never executes without knowing who is asking.

**Test:** Call the tool with no meta set and verify it returns `isError: true` with a message containing "asker".

### FR5: Unknown Employee Handling
If the asker_id doesn't match any employee's claims in the CSV, return an empty list. No error is raised.

**Test:** Call the tool as E999 (not in the data) and verify it returns `[]`.

## Guardrails

**G1: No Cross-Employee Access**
The tool filters claims to match only the asker's employee_id. It never returns claims belonging to another employee.

**How enforced:** The code filters the CSV rows where `employee_id == asker_id` before returning any data. Code review will verify this filter exists and no other employee's data can leak through.

**G2: No Hardcoded or Cached Asker**
The asker_id is read fresh from `ctx.request_context.meta` on every call. It is never hardcoded, cached, or read from the tool's arguments.

**How enforced:** Code review will verify `asker_id_from(ctx)` is called inside the tool function, and the returned value is used in the filter.

**G3: No Output Contamination**
The tool logs only to standard error (using Python's logging module). Nothing is printed to standard output, which would break the MCP protocol.

**How enforced:** Code review will verify no `print()` calls exist in the tool, only `logger.info()` or similar. The MCP server will be tested to confirm it still responds after the tool runs.

## Non-Functional Requirements

**NFR1: Library Versions**
The tool uses `mcp` 1.30.0 as pinned in `pyproject.toml`. No version changes.

**NFR2: Data Source**
The tool reads `data/expense_claims.csv` using Python's built-in `csv` module, resolved relative to the server file's location.

**NFR3: Performance**
The tool loads and parses the CSV on each call. For this small dataset (fewer than 10 claims), performance is not a concern and simplicity is preferred over caching.

# G.U.I.D.E. Audit Trail - Module 3a

## Start, 2026-12-19T05:24:18Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing code and test files, understood the pattern of search_handbook tool, created guide-docs folder structure
**Decision:** Starting Module 3a - Requirements stage next

## Requirements, 2026-12-19T05:32:23Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirement-verification-questions.md, received answers (all A), wrote requirements.md
**Decision:** Requirements ready for approval

## Requirements Approval, 2026-12-19T05:34:23Z
**Student said:** "Approve and continue"
**Done:** Requirements approved, all checklist items PASS
**Decision:** Moving to Execution Plan stage

## Execution Plan, 2026-12-19T05:35:09Z
**Student said:** "Approved and continue"
**Done:** Wrote execution-plan.md, all checklist items PASS
**Decision:** Moving to Code Generation Plan stage

## Code Generation Plan, 2026-12-19T05:36:25Z
**Student said:** "Approved and continue"
**Done:** Wrote code-generation-plan.md, all checklist items PASS
**Decision:** Moving to Code and Test Run stage

## Code and Test Run, 2026-12-19T05:39:33Z
**Student said:** "Approved and continue"
**Done:** Wrote the get_my_expense_claims tool, ran all tests, all PASS
**Decision:** Moving to Finish stage

## Finish, 2026-12-19T05:39:46Z
**Activity:** Module 3a completion

### What Was Built
Added the `get_my_expense_claims` MCP tool to `finnacle_mcp_server/server.py`. This tool returns an employee's own expense claims as JSON, ordered newest first by submission date.

### Security Implementation
The tool enforces the critical security rule: employees can only see their own claims. This is guaranteed by:
- Reading the asker from system context (`ctx.request_context.meta.asker_id`), never from the model
- Zero-input design: the tool accepts no arguments, so the model has no way to specify an employee ID
- Filtering claims where `employee_id == asker_id` before returning any data

### Key Design Decisions
- **Data source:** Reads `data/expense_claims.csv` using Python's built-in csv module
- **Sort order:** Claims are sorted by `submitted_on` date, newest first
- **Missing asker:** Raises a ValueError if no asker_id is in the request meta
- **Unknown employee:** Returns an empty list (no error) if the employee has no claims
- **Field types:** Amounts are returned as numbers (integers) for easier AI reasoning
- **Logging:** Uses logger.info() to standard error only, never print()

### Test Results Summary
- ✅ `pytest tests/test_module3a.py`: 7 passed in 4.14s
- ✅ `tools_check.py --as E017`: Returns only EXP-0033
- ✅ `tools_check.py --as E012`: Returns EXP-0031 and EXP-0027, newest first
- ✅ `check.py`: 8/8 checks passed

### Files Changed
- `finnacle_mcp_server/server.py`: Added GetMyExpenseClaimsInput model and get_my_expense_claims tool (66 lines)

### Next Steps for Student
This is part 3a. Part 3b will build the agent that decides when to call this tool. Until then, the chat page cannot use this tool - it's tested only through the MCP server directly.

## Finish Approval, 2026-12-19T05:42:09Z
**Student said:** "Approved and continue"
**Done:** Finish entry written, guide-state updated, files staged, key check passed
**Decision:** Ready for commit - waiting for student's commit message

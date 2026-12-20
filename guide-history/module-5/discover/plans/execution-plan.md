# Execution Plan - Module 5: Signed Links and First Click Wins

## Files to Change

### 1. `links.py` (the only file that changes)

Fill in the four empty functions:

1. **`sign(payload, key)`** - Compute HMAC-SHA256 and return as 64 lowercase hex characters
2. **`make_token(claim_id, decision, expires_at, key)`** - Build the token string with the signature
3. **`check_token(token, key, now)`** - Validate the token format and signature, check expiry, return (outcome, claim_id, decision)
4. **`record_decision(conn, claim_id, new_status)`** - Execute one guarded UPDATE, return True if first click

Each function is independent (no shared helper functions needed), so I can write them in order.

## Tests to Run

### Module 5 tests (locked, don't change)

- `uv run pytest tests/test_module5.py` - 10 tests that call the four functions directly

### All earlier tests

- `uv run pytest` - Confirm that filling in links.py doesn't break earlier modules

### Terminal commands (manual testing)

- `uv run approvals.py list` - Shows waiting claims with Approve and Reject links
- `uv run approvals.py decide "<link>"` - Records the decision once

### Code quality

- `uv run check.py` - Linting, type checking, formatting

## What I Will Not Do

- **Not changing** the given files: `approvals.py`, `approval_pages.py`, `tests/test_module5.py`
- **Not adding** helper functions, classes or imports beyond what Python's standard library provides (hmac, hashlib, sqlite3)
- **Not adding** logging, printing or error messages (the functions return structured results; the caller handles messages)
- **Not adding** type hints (the existing code doesn't use them)
- **Not creating** an extra test file (the locked tests are sufficient; I'll only add one if the locked tests miss something important)

## Work Breakdown

This is one unit of work: fill in four functions in one file, then test.

**Estimated lines of code:** About 40-50 lines total (each function is 8-15 lines).


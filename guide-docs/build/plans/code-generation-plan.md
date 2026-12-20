# Code Generation Plan - Module 5: Signed Links and First Click Wins

## Overview

Fill in four functions in `links.py` by replacing each `raise NotImplementedError()` with the implementation. Each function is independent, so I'll write them in order from simplest to most complex.

## Steps

### Step 1: Import the required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py` (after the docstring, before the existing `import sqlite3`)

### Step 2: Implement `sign(payload, key)`
- [x] Compute HMAC-SHA256: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Convert to hexadecimal: `.hexdigest()` returns lowercase hex
- [x] Return the 64-character hex string

**Why this order:** This is the simplest function (3 lines) and is used by `make_token()`.

### Step 3: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

**Why this order:** Depends on `sign()`, so write it second. Still simple (3 lines).

### Step 4: Implement `check_token(token, key, now)`
- [x] Split the token by dots: `token.split('.')` and check length is exactly 4
- [x] Extract the four parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches the pattern `EXP-\d+` using a regex or manual check
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is all digits and parse it: `int(expiry_str)`
- [x] Validate signature is exactly 64 characters and all are `[0-9a-f]`
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Recompute the signature: `expected = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected)` (never `==`)
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If all checks pass, return `("ok", claim_id, decision)`

**Why this order:** This is the most complex function (needs validation and signature comparison), but doesn't depend on `record_decision()`.

### Step 5: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Use parameters: `(new_status, claim_id)`
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click), `False` otherwise (already decided or not waiting)
- [x] Don't commit (the caller handles the transaction)

**Why this order:** Independent of the token functions, write it last.

## Verification After Each Step

- **After Step 1:** No syntax errors when importing
- **After Steps 2-5:** Run `uv run pytest tests/test_module5.py` to see which tests pass
- **After all steps:** All tests pass, then run full test suite and terminal commands

## Key Implementation Details

1. **Signature comparison (Step 4):** Use `hmac.compare_digest(signature, expected)`, never `==`, to prevent timing attacks where an attacker measures how long the comparison takes.

2. **Guarded UPDATE (Step 5):** The WHERE clause includes `status = 'manager_review'`, so only one transaction can change the row. The other gets rowcount 0.

3. **Validation order (Step 4):** Check format first (cheap), then signature (expensive), so malformed tokens fail fast.

4. **No exceptions:** Each function returns a value that the caller can check. `check_token()` returns invalid/expired/ok; `record_decision()` returns True/False.


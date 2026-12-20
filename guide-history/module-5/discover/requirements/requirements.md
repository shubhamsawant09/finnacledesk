# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Build four functions in `links.py` that make and verify cryptographically signed approval links, and record the manager's decision exactly once, even if two clicks arrive at the same moment. Each link carries an HMAC-SHA256 signature that proves the desk made it, so a forged or altered link is refused.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256

`sign(payload, key)` computes the HMAC-SHA256 of the payload (UTF-8 encoded) using the given key, and returns the result as 64 lowercase hexadecimal characters. This signature proves the payload hasn't been altered.

**How tested:** The test file checks that the signature for a known payload and key matches the expected hex string, that different payloads produce different signatures, and that the output is 64 hex characters.

### FR2: Make a signed token

`make_token(claim_id, decision, expires_at, key)` builds a token in the exact format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots. The token cannot be altered without breaking the signature.

**How tested:** The test file checks that a good token has the right format (three dots, correct parts), that `check_token()` accepts it, and that changing any part makes the token invalid.

### FR3: Validate a token with strict checks

`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is "ok", "expired" or "invalid". A token is invalid if it doesn't have exactly four parts separated by dots, the claim ID doesn't match the pattern `EXP-\d+`, the decision is not "approve" or "reject", the expiry is not all digits, the signature is not exactly 64 hexadecimal characters, or the signature doesn't match (compared with `hmac.compare_digest` to prevent timing attacks). A token is expired if `now >= expires_at`. For invalid tokens, return empty strings for claim_id and decision.

**How tested:** The test file checks that a good token returns "ok" with the correct claim_id and decision, that changing any character makes it invalid, that a token signed with another key is invalid, that badly formed tokens are invalid, and that a token with `now >= expiry` is expired.

### FR4: Record the decision only once (first click wins)

`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to 'manager' only if the claim's current status is 'manager_review'. It uses one guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether this click was first: 1 means the decision was recorded, 0 means someone already decided. The function returns `True` if this was the first click, `False` otherwise. It doesn't commit, because the caller (`approvals.py`) runs it inside its own transaction.

**How tested:** The test file checks that the first click records the decision and returns `True`, that a second click changes nothing and returns `False`, and that a claim not in 'manager_review' status is never changed.

## Guardrails (what must never happen, and how code enforces it)

### G1: A forged or altered link must never be accepted

**Enforcement:** Every token carries an HMAC-SHA256 signature computed over the claim_id, decision and expiry. `check_token()` recomputes the signature and compares it with `hmac.compare_digest`, which takes constant time regardless of how many characters match, so an attacker can't learn anything from timing. Changing even one character breaks the signature.

### G2: Two clicks at the same moment must not both record a decision

**Enforcement:** `record_decision()` uses one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. Only one transaction can change the row from 'manager_review' to the new status; the other sees that the status is no longer 'manager_review' and changes nothing. No separate read-then-write, which could let both clicks pass the read.

### G3: The secret key must never leave approvals.py

**Enforcement:** The key is loaded by `approvals.py` and passed to the functions in `links.py`. These functions never print, log or write the key anywhere. The key file `data/approval.key` is already in `.gitignore`, so it won't be committed.

### G4: Timing attacks must not reveal how much of a signature matched

**Enforcement:** `check_token()` uses `hmac.compare_digest` to compare signatures, never `==`. This function takes the same time whether the signatures match completely, partially or not at all.

## Success Criteria

The module is done when:

1. `uv run pytest tests/test_module5.py` passes all tests (the locked test file that calls the four functions directly).

2. `uv run pytest` passes all tests, including earlier modules' tests.

3. `uv run approvals.py list` shows at least one claim waiting for the manager, with Approve and Reject links.

4. `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved", and running the same command again prints "Decision already recorded".

5. `uv run check.py` passes all checks (linting, type checking, formatting).


# Requirement Verification Questions - Module 5

## Question 1: Claim ID format validation

Should `check_token()` reject tokens with claim IDs that don't match the EXP-NNNN pattern (like "CLAIM-123" or "EXP-99999999")?

A. **Yes, reject any claim ID that doesn't match the pattern EXP-\d+ (recommended)**  
   *Reason:* The docstring says claim IDs look like EXP-0035, so enforcing this prevents malformed tokens from reaching the database layer.

B. No, accept any claim ID format and let the database query handle it  
   *Reason:* Simpler validation logic, and the database won't find non-existent claims anyway.

C. Only check that the claim ID is not empty  
   *Reason:* Minimal validation, fastest performance.

D. Other (please describe)

**Recommended:** A  
**Why:** Defense in depth—catch malformed tokens early with clear feedback.

[Answer]: A

---

## Question 2: Token parts separator

The token format is `claim_id.decision.expiry.signature`. Should the validation reject tokens with the wrong number of dots (like extra dots in a claim ID)?

A. **Yes, reject if the token doesn't split into exactly 4 parts (recommended)**  
   *Reason:* The docstring specifies the exact format with 3 dots, so strict validation prevents ambiguity.

B. No, just take the first part as claim_id, second as decision, etc.  
   *Reason:* More lenient, handles edge cases automatically.

C. Other (please describe)

**Recommended:** A  
**Why:** Tokens should follow one exact format to avoid confusion and potential security issues.

[Answer]: A

---

## Question 3: Decision value validation

Should `check_token()` reject tokens with decisions other than "approve" or "reject" (like "APPROVE", "pending", or "delete")?

A. **Yes, reject if decision is not exactly "approve" or "reject" (recommended)**  
   *Reason:* The docstring says decision is "approve or reject", and these map to specific database statuses.

B. Accept any decision value and let the caller handle unknown values  
   *Reason:* More flexible for future expansion.

C. Accept case-insensitive versions (Approve, REJECT, etc.)  
   *Reason:* More user-friendly.

D. Other (please describe)

**Recommended:** A  
**Why:** Strict validation matches the specification and prevents errors.

[Answer]: A

---

## Question 4: Expiry timestamp validation

Should `check_token()` validate that the expiry is a reasonable Unix timestamp (like checking it's not negative or absurdly large)?

A. **Just check that it's all digits and can be parsed as an integer (recommended)**  
   *Reason:* The docstring says "expiry is digits", and approvals.py already stores the correct expiry, so a simple format check is enough.

B. Also check that the expiry is a reasonable value (between 2020 and 2100, for example)  
   *Reason:* Catch obviously wrong timestamps.

C. No validation beyond what int() does  
   *Reason:* Simplest approach.

D. Other (please describe)

**Recommended:** A  
**Why:** Balance between validation and simplicity; range checks add complexity without much benefit since the system controls the expiry values.

[Answer]: A

---

## Question 5: Signature format validation

Should `check_token()` check that the signature is exactly 64 hexadecimal characters before computing the HMAC?

A. **Yes, check length is 64 and all characters are [0-9a-f] (recommended)**  
   *Reason:* The docstring says signature is "64 hex characters", so validate this before the expensive HMAC computation.

B. Just check the length is 64  
   *Reason:* Faster validation, and the compare_digest will fail on non-hex characters anyway.

C. No format check, just compute the HMAC and compare  
   *Reason:* Simplest code, one comparison handles everything.

D. Other (please describe)

**Recommended:** A  
**Why:** Fail fast on obviously malformed tokens before doing cryptographic operations.

[Answer]: A

---

## Question 6: Transaction isolation for record_decision

The rule says `record_decision()` doesn't commit, but should it validate that it's being called inside a transaction?

A. **No validation needed (recommended)**  
   *Reason:* The docstring says "approvals.py runs this inside its own transaction", so the caller is responsible. Adding checks adds complexity.

B. Yes, check and raise an error if not in a transaction  
   *Reason:* Defensive programming to catch misuse.

C. Other (please describe)

**Recommended:** A  
**Why:** Trust the caller as specified in the contract; the given code (approvals.py) handles transactions correctly.

[Answer]: A

---

## Assumptions

1. The secret key is always 32 bytes (approvals.py creates it this way with `secrets.token_bytes(32)`).

2. Token expiry is compared exactly: `now >= expiry` means expired (the test file confirms this with `NOW` and `NOW - 1`).

3. The signature in a token is lowercase hexadecimal (the test expects this, and Python's `hex()` produces lowercase).

4. `record_decision()` returns `True` if this click recorded the decision (rowcount is 1), and `False` if someone already decided (rowcount is 0).

5. The claim_id in `record_decision()` is trusted (it came from a validated token), so no additional validation is needed there.


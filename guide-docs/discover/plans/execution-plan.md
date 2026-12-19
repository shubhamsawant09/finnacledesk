# Execution Plan - Module 4: decide_claim

## Files to Change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules:
- FIN-001: Check amount against meal_limit for the employee's grade
- FIN-003: Check expense_date against the 30-day deadline
- FIN-008: Check for duplicates using earlier_claims

The function will return a dict with decision, decided_by, and checks.

## Implementation Order

1. **Add a vendor normalization helper** inside decide_claim() that converts a vendor string to lowercase and collapses whitespace runs to single spaces (matching the logic in claims_store.py but kept local since the function must be pure).

2. **Build the duplicate detection set** from earlier_claims: a set of (normalized_vendor, expense_date) tuples, built once before any checks run.

3. **Implement the three rule checks** in order, each building a check dict with rule_id, name, checked, and passed:
   - FIN-001: Look up the grade in rules["meal_limit"], compare amount to the limit
   - FIN-003: Parse expense_date to a date object, calculate age in days, compare to rules["max_age_days"]
   - FIN-008: Normalize the claim's vendor, build a (normalized_vendor, expense_date) tuple, check if it's in the duplicate set

4. **Determine the decision and decided_by** based on which checks passed:
   - If FIN-008 fails (duplicate found), return "refused" with decided_by "FIN-008"
   - Else if FIN-003 fails (too old), return "refused" with decided_by "FIN-003"
   - Else if FIN-001 fails (over limit or unknown grade), return "manager_review" with decided_by ""
   - Else all three pass, return "approved" with decided_by "AUTO-001"

5. **Return the result dict** with decision, decided_by, and the list of three checks.

## Tests to Write

No new test files needed. The locked tests in `tests/test_module4.py` cover all the requirements:
- 11 tests covering approval, refusal, manager review, duplicate detection, deadline checking, meal limits by grade, decision priority, and check trail format

## What We Will Not Do

- Not changing any given files (claim_decision.py, receipt_flow.py, claims_store.py, handler.py, tests/test_module4.py)
- Not adding type hints or docstring changes (the existing docstring in claim_rules.py is the contract)
- Not adding validation for malformed input (we trust claim_decision.py to validate before calling)
- Not importing from the data layer (claims_store) or calling any external systems (the function is pure)

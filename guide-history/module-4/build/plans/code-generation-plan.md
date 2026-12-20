# Code Generation Plan - Module 4: decide_claim

## Steps

- [x] **Step 1:** Add a vendor normalization helper function inside decide_claim() that takes a vendor string, converts it to lowercase, and uses a regex to collapse all runs of whitespace (spaces, tabs) to single spaces. This matches the logic in claims_store.normalise_vendor() but is kept local to maintain the pure function requirement.

- [x] **Step 2:** Build the duplicate detection set from earlier_claims. Create a set of (normalized_vendor, expense_date) tuples by iterating through earlier_claims once. Each tuple uses the normalized vendor and the expense_date string as-is. This set is built before any rule checks run, so each duplicate check is a single O(1) lookup.

- [x] **Step 3:** Implement FIN-001 meal limit check. Look up claim["grade"] in rules["meal_limit"]. If the grade is not found (empty string, or not in the dict), or if claim["amount"] exceeds the limit, the check fails. If amount is at or below the limit, the check passes. Build a check dict with rule_id "FIN-001", name "Meal limit for grade", checked field showing "amount: X, limit for grade Y: Z" (or "grade: X not found in rules" if unknown), and passed bool.

- [x] **Step 4:** Implement FIN-003 deadline check. Parse claim["expense_date"] (YYYY-MM-DD string) to a datetime.date object. Calculate the age in days as (today - expense_date).days. If age <= rules["max_age_days"], the check passes; otherwise it fails. Build a check dict with rule_id "FIN-003", name "Submitted within deadline", checked field showing "expense_date: YYYY-MM-DD, age: N days, max: M days", and passed bool.

- [x] **Step 5:** Implement FIN-008 duplicate check. Normalize claim["vendor"], build a tuple (normalized_vendor, claim["expense_date"]), and check if it exists in the duplicate set. If found, the check fails; otherwise it passes. Build a check dict with rule_id "FIN-008", name "No duplicate claim", checked field showing "vendor: X, date: Y" (and "duplicate found" or "no duplicate" as appropriate), and passed bool.

- [x] **Step 6:** Determine decision and decided_by based on the three checks. Check in this order: if FIN-008 failed, return decision "refused" with decided_by "FIN-008". Else if FIN-003 failed, return decision "refused" with decided_by "FIN-003". Else if FIN-001 failed (amount over limit or grade not found), return decision "manager_review" with decided_by "". Else all three passed, return decision "approved" with decided_by "AUTO-001".

- [x] **Step 7:** Return the result dict with keys: "decision" (string), "decided_by" (string), and "checks" (list of three check dicts in order FIN-001, FIN-003, FIN-008).

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 9:** Run `uv run pytest` to verify all earlier module tests still pass.

- [x] **Step 10:** Run `uv run check.py` to verify code style and format.

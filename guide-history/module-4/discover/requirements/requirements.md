# Requirements - Module 4: decide_claim in plain Python

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review. The decision is made in pure Python code — no AI call, no files, no database — so it cannot be fooled by text printed on a receipt. All data the function needs arrives as arguments, making it easy to test.

## Functional Requirements

### FR1: Meal Limit Rule (FIN-001)
Check the claim amount against the meal limit for the employee's grade. If the grade has no limit in the rules dict, or if the amount exceeds the limit, the claim goes to manager review (not approval). Amounts at or below the limit pass.

**Test:** A ₹2500 claim for grade 3 passes (at the limit). A ₹2501 claim for grade 3 goes to manager review. An unknown grade (empty string or not in the rules) goes to manager review.

### FR2: Deadline Rule (FIN-003)
Check the expense date against today's date. Claims that are at most `max_age_days` old pass (30 days passes). Claims 31 days or older are refused with decided_by "FIN-003".

**Test:** An expense dated exactly 30 days before today passes. An expense 31 days old is refused by FIN-003.

### FR3: Duplicate Rule (FIN-008)
Check if any earlier claim has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe Aroma" matches "CAFE  AROMA". If a duplicate exists, refuse with decided_by "FIN-008". Duplicates are detected using a set of (normalized_vendor, date) pairs built once from earlier_claims, so each check is a single lookup.

**Test:** A claim matching an earlier claim's vendor (ignoring case and spaces) and date is refused by FIN-008. Same vendor on a different day is not a duplicate.

### FR4: Decision Priority
Check the three rules in order: FIN-001, FIN-003, FIN-008. If a claim is both late and a duplicate, FIN-008 (duplicate) wins because duplicates are checked last.

**Test:** A claim that is 31+ days old AND a duplicate of an earlier claim is refused with decided_by "FIN-008".

### FR5: Approval Only When All Rules Pass
Return decision "approved" with decided_by "AUTO-001" only when all three rules pass. Any rule that fails (over the limit, too old, duplicate) or any unclear situation (no known limit for the grade) must result in either "refused" (for FIN-003 or FIN-008) or "manager_review" (for FIN-001 or anything else not clearly fine).

**Test:** A claim passing all three rules returns decision "approved" with decided_by "AUTO-001".

### FR6: Check Trail
Return a list of checks, one per rule, in order: FIN-001, FIN-003, FIN-008. Each check records `{"rule_id": ..., "name": ..., "checked": "...", "passed": True/False}`. The "checked" field states what was compared using a terse format: "amount: 2500, limit for grade 3: 2500".

**Test:** Every check has a non-empty "checked" string and a boolean "passed" value.

## Guardrails

**G1: Pure Function, No External Dependencies**
`decide_claim()` has no AI calls, no file reads, no database queries, and no clock access. It imports only from Python's standard library (datetime). Every piece of data it needs comes in as an argument.

**How enforced:** Code review will verify that the function signature matches the docstring contract and that no calls to external systems (AI models, files, databases, os.time) exist in the implementation. The locked tests run without any keys, files, or database setup.

**G2: Duplicates Always Refused, Never Sent to Review**
A duplicate claim is refused (FIN-008), never sent to manager review. This ensures that filing the same receipt twice is caught and stopped immediately.

**How enforced:** Code review will verify that when the duplicate check fails, the function returns decision "refused" with decided_by "FIN-008", not "manager_review". The test `test_a_duplicate_is_refused_by_fin_008` verifies this.

**G3: Conservative Approval (Anything Unclear Goes to a Person)**
Automatic approval (AUTO-001) happens only when all three rules clearly pass. Any unclear situation — a grade with no known limit, an amount over the limit, or any other unexpected condition — results in either refusal (for deadline/duplicate violations) or manager review. The code never approves a claim unless it is certain the claim is fine.

**How enforced:** Code review will verify that the function returns "approved" only when FIN-001, FIN-003, and FIN-008 all pass. The tests verify that unknown grades, amounts over the limit, late claims, and duplicates are never approved.

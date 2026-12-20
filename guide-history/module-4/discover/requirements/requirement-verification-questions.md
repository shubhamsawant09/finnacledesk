# Requirements Verification Questions - Module 4

## Question 1: Order of rule checking
When a claim fails multiple rules (e.g., both past the deadline AND a duplicate), which refusal reason should decide_claim() report?

A. The first rule that fails (FIN-001, then FIN-003, then FIN-008)  
B. The last rule that fails (FIN-008 wins over FIN-003)  
C. FIN-008 (duplicate) always wins if it fails  
D. Other (please describe)

**Recommended: C** — The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that a duplicate that is also late is refused with FIN-008, so duplicates take priority.

[Answer]: C

## Question 2: Exact vendor matching normalization
When comparing vendors for duplicates, how should extra spaces and capitals be handled?

A. Normalize to lowercase and collapse all runs of whitespace (including tabs) to single spaces, then compare  
B. Normalize to lowercase only, keeping spaces as they are  
C. Remove all spaces and lowercase  
D. Other (please describe)

**Recommended: A** — The docstring says "ignoring capitals and extra spaces". The claims_store.py already has a `normalise_vendor()` helper that does exactly this pattern. We should follow the same logic.

[Answer]: A

## Question 3: Date comparison
The deadline rule checks if an expense is "at most 30 days old". Does this mean:

A. 30 days or less passes (expense_date >= today - 30 days), 31+ days fails  
B. Less than 30 days passes, 30 days exactly fails  
C. Other (please describe)

**Recommended: A** — The test `test_thirty_days_old_passes` verifies that expense_date "2026-11-09" passes when today is "2026-12-09" (exactly 30 days), and `test_thirty_one_days_old_is_refused_by_fin_003` shows 31 days fails.

[Answer]: A

## Question 4: What counts as "not clearly fine" for manager review?
Which of these should go to manager_review rather than approval?

A. A grade that exists in the rules but the amount equals the limit (e.g., ₹2500 for grade 3)  
B. A grade that doesn't exist in the rules (e.g., grade "" or "4")  
C. A grade that has a negative or zero meal limit in the CSV  
D. All of B and C, but not A

**Recommended: D** — The test `test_exactly_at_the_meal_limit_passes` shows that meeting the limit exactly is fine. But `test_no_known_limit_for_the_grade_goes_to_the_manager` shows unknown grades go to review.

[Answer]: D

## Question 5: Format of the "checked" field
Each check must record "what was compared" in the `checked` field. How specific should this be?

A. Just the values compared, e.g., "2500 against 2500"  
B. A complete sentence explaining what was checked, e.g., "Amount ₹2,500 compared to grade 3 limit of ₹2,500"  
C. The specific values with minimal context, e.g., "amount: 2500, limit for grade 3: 2500"  
D. Other (please describe)

**Recommended: C** — The test `test_each_check_says_what_was_compared` only requires that `check["checked"]` exists and is non-empty. Looking at claim_decision.py's AUTO-001 checks, they use a terse format like "category read from the receipt: meal". We should match that style.

[Answer]: C

## Question 6: Handling edge cases in input data
How should decide_claim() handle unexpected input data?

A. Validate inputs strictly and raise exceptions for invalid data (e.g., negative amounts, invalid dates)  
B. Treat any unclear or invalid inputs as "not clearly fine" and send to manager_review  
C. Trust that claim_decision.py has already validated the data before calling decide_claim()  
D. Other (please describe)

**Recommended: C** — The docstring says the function is "pure" with no side effects. The tests all use clean data. The validation should happen in claim_decision.py (the given file), not in decide_claim(). We focus only on applying the three rules.

[Answer]: C

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **The function is called only after validation**: claim_decision.py ensures valid data before calling decide_claim(), so we don't need defensive checks for malformed dates or negative amounts.

2. **Earlier claims include all statuses**: The earlier_claims list from claims_store.get_claims_for() includes approved, refused, and manager_review claims. The duplicate check applies to all of them.

3. **Vendor normalization is in decide_claim()**: Even though claims_store.py has a normalise_vendor() helper, decide_claim() must be pure (no imports from the data layer), so we'll implement the same logic inline.

4. **Date objects, not strings**: The docstring specifies `today: date` and says "dates are compared as dates", so we'll parse expense_date strings to datetime.date objects for comparison.

5. **One deliverable**: Only decide_claim() changes. Everything else (claim_decision.py, receipt flow, storage) is given and working.

Please review these questions and assumptions. I'll write the requirements document once you've answered.

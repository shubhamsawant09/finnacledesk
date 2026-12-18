# Requirement Verification Questions: Module 2

Before I write the requirements, I want to verify my understanding. Please answer each question below.

## Questions

### Q1: Rule text boundaries
When extracting a rule's text, should I include the heading line itself (e.g., "### **FIN-001 Meals**") in the text field, or only the content that follows it?

**Options:**
A. Include the heading in the text field  
B. Exclude the heading from the text field (only the content below)  
C. Include it in full_content but not in text  
D. Other (please describe)

**Recommended:** B - The heading is already captured in rule_id and title. The text field should contain only the rule's body content (from after the heading until the next heading).

**Reason:** The test checks that FIN-001's text contains "2,500" and not "FIN-003", suggesting the text is just the paragraph between headings.

[Answer]: B

---

### Q2: Whitespace and empty lines in rule text
Should I preserve empty lines within a rule's text, or trim all leading/trailing whitespace and collapse internal spacing?

**Options:**
A. Preserve all whitespace exactly as it appears  
B. Strip leading/trailing whitespace, but preserve internal structure  
C. Collapse all whitespace to single spaces  
D. Other (please describe)

**Recommended:** B - Strip leading and trailing whitespace from each rule's text, but keep the internal paragraph structure intact for readability.

**Reason:** Makes the text clean for embedding and display, while maintaining the rule's formatting.

[Answer]: B

---

### Q3: Score calculation precision
When converting ChromaDB's cosine distance to a score (1 - distance), should I clamp negative values to 0 or allow them?

**Options:**
A. Clamp to [0, 1] range (max(0, min(1, 1 - distance)))  
B. Trust ChromaDB to always return distances in [0, 2]  
C. Raise an error if the score goes outside [0, 1]  
D. Other (please describe)

**Recommended:** A - Clamp the score to [0, 1] to handle any edge cases, even though ChromaDB cosine distances should normally be in [0, 2].

**Reason:** The requirement says "kept between 0 and 1" suggesting defensive programming.

[Answer]: A

---

### Q4: Rule ID extraction order in reply
When a reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also, FIN-001 covers Y."), should found_rule_ids() return it once or multiple times?

**Options:**
A. Return each ID only once, in order of first mention  
B. Return each ID every time it appears  
C. Return each ID with a count  
D. Other (please describe)

**Recommended:** A - Return each rule ID only once, in the order the reply first mentions it.

**Reason:** The test shows `["FIN-001"]` as a list, and handler.py uses it to filter citations, suggesting unique IDs.

[Answer]: A

---

### Q5: Case sensitivity for rule ID matching
Should the RULE_ID regex in found_rule_ids() match only uppercase IDs (FIN-001), or also lowercase (fin-001)?

**Options:**
A. Match only uppercase (strict)  
B. Match case-insensitively  
C. Convert reply to uppercase before matching  
D. Other (please describe)

**Recommended:** A - Match only uppercase, as the handbook uses only uppercase IDs and Gemini should follow that format.

**Reason:** The given RULE_ID pattern is `r"\b[A-Z]+-\d{3}\b"` which only matches uppercase.

[Answer]: A

---

### Q6: Handling rules without clear boundaries
If the handbook has content after the last rule (e.g., a footer or notes section) that doesn't start with a rule heading, should that be:

**Options:**
A. Ignored (only content starting with rule headings is captured)  
B. Included with the last rule  
C. Treated as a separate item  
D. Other (please describe)

**Recommended:** A - Ignore any content that doesn't start with a rule heading. The handbook ends with AUTO-001 and the "How to claim" section, which isn't a rule.

**Reason:** The test expects exactly 12 rules, so non-rule content should be excluded.

[Answer]: A

---

## Assumptions

Based on my reading of the code and tests, I'm making these assumptions:

1. **The handbook format is stable:** All rule headings follow the pattern `### **RULE-ID Title**` or after cleaning `### RULE-ID Title`, with rule IDs matching `[A-Z]+-\d{3}`.

2. **ChromaDB query returns results sorted:** The `collection.query()` method returns results best-first by default when using cosine distance.

3. **Empty text is acceptable:** If a rule heading is immediately followed by another heading (unlikely but possible), the rule's text would be empty after trimming.

4. **The TOP_K constant controls result count:** The search should return at most TOP_K results (currently 5), not necessarily all matches above some threshold.

5. **Passage metadata from ChromaDB:** When we query ChromaDB, the metadata fields (rule_id, title, text, source) are available from the stored metadata, not recalculated.

6. **No duplicate rule IDs in the handbook:** Each rule ID appears exactly once as a heading in the handbook.

Please fill in your answers in the `[Answer]:` lines above. If you have corrections to any assumptions, please note them as well.

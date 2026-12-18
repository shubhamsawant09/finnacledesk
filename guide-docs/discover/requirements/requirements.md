# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only rules the search actually found as sources. This makes answers checkable: the finance team can verify every citation.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Extract each rule from the handbook as a separate passage with its ID, title, and text.

**How it works:** The `split_into_rules()` function uses a regex to find rule headings (e.g., "### FIN-001 Meals"). Each rule's text runs from the end of its heading to the start of the next heading. The function returns a list of dicts, each with:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")  
- `text`: The rule's body content, with leading/trailing whitespace trimmed
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** Split the saved handbook into exactly 12 rules. FIN-001's text contains "2,500" (the limits) but not "FIN-003" (the next rule).

---

### FR2: Find relevant rules by meaning
**What:** Given a question, return the TOP_K handbook passages most similar in meaning, best match first.

**How it works:** The `search()` function converts the question to a vector using `embed_question()`, queries the ChromaDB collection for the TOP_K nearest passages, and returns them with a similarity score from 0 (unrelated) to 1 (identical meaning). The score is calculated as `1 - cosine_distance`, clamped to [0, 1].

**Test:** Ask "How many days do I have to claim?" The closest passage is FIN-003 (submission deadline) with a score above 0.99. All returned passages are sorted best-first with scores between 0 and 1.

---

### FR3: Show only real rule IDs as sources
**What:** Filter out any rule IDs that Gemini invents, keeping only IDs the search actually found.

**How it works:** The `found_rule_ids()` function scans the reply for all uppercase rule IDs (pattern: `[A-Z]+-\d{3}`), checks which ones appear in the passages list, and returns them in the order the reply first mentions them (each ID once). If Gemini mentions FIN-099 but the search only found FIN-001 and FIN-003, the result is only the found IDs.

**Test:** A reply mentioning "FIN-099 and FIN-001" with passages `[FIN-001, FIN-003]` returns `["FIN-001"]`. The made-up FIN-099 never appears as a source in the UI.

## Guardrails

**G1: No secrets in logs or output**  
API keys stay in `.env` and are never printed or logged. The key check (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) must find nothing before commit.

**G2: Passage boundaries are strict**  
A rule's text stops exactly at the next rule's heading. No rule can swallow another rule's content, which would corrupt the search results.

**G3: Only found IDs become sources**  
`found_rule_ids()` uses only the passages parameter, not an AI call or external lookup. If an ID isn't in the passages list, it's never returned. This prevents hallucinated rules from appearing as citations.

## How Requirements Will Be Tested

| Requirement | Test Method | Pass Condition |
|-------------|-------------|----------------|
| FR1: Parse rules | `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` | 12 rules, each with valid ID, title, text, full_content |
| FR1: Text boundaries | `pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` | FIN-001 text has "2,500", not "FIN-003" |
| FR2: Vector search | `pytest tests/test_module2.py::test_the_closest_rule_comes_first` | FIN-003 first, score > 0.99 |
| FR2: Sorted results | `pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` | Scores descending, all in [0,1], all fields present |
| FR3: Filter IDs | `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` | Reply with FIN-099, FIN-001 returns only ["FIN-001"] |
| FR3: Handler integration | `pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` | Citations list excludes FIN-099 |
| G1: No secrets | `git diff --cached ... | grep ...` | No output (no keys found) |
| All functions | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| Integration | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001 |
| Hallucination guard | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 |
| System health | `uv run check.py` | All checks PASS |

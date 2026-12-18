# Code Generation Plan: Module 2

## Implementation Steps

### Part 1: Parse handbook into rules

- [x] **Step 1.1:** Implement `split_into_rules()` in `build_index.py`
  - Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
  - For each match, store the start position and extract rule_id (group 1) and title (group 2)
  - After collecting all matches, iterate through them to extract text between consecutive headings
  - For the last rule, text runs from its heading to the end of the document
  - Strip leading/trailing whitespace from each rule's text
  - Build `full_content = f"{rule_id} {title}\n\n{text}"`
  - Return list of dicts with keys: rule_id, title, text, full_content

- [x] **Step 1.2:** Test parsing with unit tests
  - Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
  - Verify 12 rules extracted with valid IDs

- [x] **Step 1.3:** Test text boundaries
  - Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
  - Verify FIN-001's text contains "2,500" but not "FIN-003"

### Part 2: Search handbook by meaning

- [x] **Step 2.1:** Implement `search()` in `handbook_search.py`
  - Call `question_vector = embed_question(question)` to get the question embedding
  - Call `collection = open_collection()` to get the ChromaDB collection
  - Query: `results = collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
  - Extract results: ids, distances, and metadatas from the query response
  - Build passage list: for each result, create dict with metadata fields plus calculated score
  - Calculate score: `score = max(0, min(1, 1 - distance))` to clamp to [0, 1]
  - Return the list of passages (already sorted best-first by ChromaDB)

- [x] **Step 2.2:** Test search returns closest rule first
  - Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
  - Verify FIN-003 comes first with score > 0.99 (using fake embedder)

- [x] **Step 2.3:** Test search result structure
  - Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
  - Verify scores descending, all in [0, 1], all required fields present

### Part 3: Filter found rule IDs

- [x] **Step 3.1:** Implement `found_rule_ids()` in `handbook_search.py`
  - Create set of passage IDs: `found_ids = {p["rule_id"] for p in passages}`
  - Find all IDs in reply: `mentioned_ids = RULE_ID.findall(reply)`
  - Filter and deduplicate: iterate through mentioned_ids, keep only those in found_ids, skip duplicates
  - Use a list and a seen set to preserve order while deduplicating
  - Return the filtered list of rule IDs

- [x] **Step 3.2:** Test rule ID filtering logic
  - Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
  - Verify reply with FIN-099 and FIN-001 returns only ["FIN-001"]

- [x] **Step 3.3:** Test handler integration blocks made-up IDs
  - Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
  - Verify citations list excludes FIN-099 (hallucinated rule)

### Part 4: Integration testing

- [x] **Step 4.1:** Build the full handbook index
  - Run `uv run build_index.py`
  - Verify output ends with "Rules indexed: 12"
  - Check that `chroma_data/` directory is created with index files

- [x] **Step 4.2:** Test meal limit question via CLI
  - Run `uv run ask.py "What is my meal limit?" --as E012`
  - Verify response includes FIN-001 in citations
  - Verify only rules mentioned in the reply appear in citations

- [x] **Step 4.3:** Test hallucination guard via CLI
  - Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - Verify no citation for FIN-099 appears (since it doesn't exist in handbook)

- [x] **Step 4.4:** Run full system checks
  - Run `uv run check.py`
  - Verify all checks pass, including "Handbook Index (Module 2)"

### Part 5: Final verification

- [x] **Step 5.1:** Run complete test suite
  - Run `uv run pytest tests/test_module2.py -v`
  - Verify all tests pass (live test skipped)
  - Quote the final summary line showing pass count

- [x] **Step 5.2:** Verify no secrets in code
  - Check that no API keys appear in the three functions
  - `.env` file is never opened or read in the implementations

## Completion Criteria

All checkboxes above must be ticked, with real output captured for:
- Pytest summary line showing all tests passed
- Build index output ending with "Rules indexed: 12"
- CLI test showing FIN-001 citation
- CLI test showing no FIN-099 citation
- check.py showing all checks pass

# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` implementation
**What changes:** Fill in the `split_into_rules(text)` function (currently raises `NotImplementedError`).

**Why:** This function parses the cleaned handbook text into individual rule passages that will be embedded and stored in ChromaDB.

**What it does:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., "### FIN-001 Meals")
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from after the heading to the start of the next heading (or end of document)
- Strip leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Lines affected:** Approximately lines 60-70 (the function body)

---

### 2. `handbook_search.py` - Add `search()` implementation
**What changes:** Fill in the `search(question)` function (currently raises `NotImplementedError`).

**Why:** This function performs the vector similarity search to find relevant handbook passages for a given question.

**What it does:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection for TOP_K nearest neighbors using cosine distance
- For each result, extract metadata (rule_id, title, text, source) and calculate score as `max(0, min(1, 1 - distance))`
- Return list of passage dicts sorted best-first, each with: rule_id, title, text, source, score

**Lines affected:** Approximately lines 54-65 (the function body)

---

### 3. `handbook_search.py` - Add `found_rule_ids()` implementation
**What changes:** Fill in the `found_rule_ids(reply, passages)` function (currently raises `NotImplementedError`).

**Why:** This function filters Gemini's reply to keep only rule IDs that the search actually found, preventing hallucinated citations.

**What it does:**
- Create a set of rule IDs from the passages list for fast lookup
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Filter to keep only IDs that exist in the passages set
- Preserve the order of first mention (deduplicate while maintaining order)
- Return list of found rule IDs in mention order

**Lines affected:** Approximately lines 69-80 (the function body)

---

## Tests to Run

### Unit tests (locked, do not modify)
- `uv run pytest tests/test_module2.py` - All module 2 tests must pass (live test skipped by default)

### Integration tests (via CLI and scripts)
- `uv run build_index.py` - Must complete and show "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - Must cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Must show no citation for FIN-099
- `uv run check.py` - All system checks must pass

---

## What Will NOT Be Done

**No changes to:**
- Download and embedding logic in `build_index.py` (given, already works)
- `open_collection()` and `embed_question()` in `handbook_search.py` (given, already works)
- `handler.py` integration logic (given, already works)
- `main.py`, `ui/`, or any server code (given, already works)
- `tests/test_module2.py` (locked test file)

**No new features:**
- No caching of search results
- No relevance threshold filtering (always return TOP_K results)
- No fuzzy matching or synonym expansion
- No re-ranking of search results
- No query expansion or query rewriting

**Scope boundary:** This module implements basic RAG: split, search, and filter. Any improvements to search quality, caching, or UI enhancements are out of scope and can be suggested at the end.

---

## Order of Implementation

1. **First:** `split_into_rules()` - Parse the handbook so we can build the index
2. **Second:** `search()` - Query the index to find relevant passages  
3. **Third:** `found_rule_ids()` - Filter rule IDs from Gemini's reply

This order follows the data flow: parse → search → filter.

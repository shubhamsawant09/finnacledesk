# Audit Trail: Module 2

## Start, 2026-12-18T10:27:09Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code and created guide-state.md
**Decision:** Starting Module 2 from Requirements stage

## Requirements, 2026-12-18T10:29:48Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md covering the three functions and their tests
**Decision:** Awaiting approval to proceed to execution plan

## Requirements approval, 2026-12-18T10:41:00Z
**Student said:** "approved, continue"
**Done:** Requirements approved
**Decision:** Moving to execution plan

## Execution plan, 2026-12-18T10:41:00Z
**Student said:** (continuing from approval)
**Done:** Wrote execution-plan.md listing three functions in two files
**Decision:** Awaiting approval to proceed to code generation plan

## Execution plan approval, 2026-12-18T10:42:39Z
**Student said:** "approved, continue"
**Done:** Execution plan approved
**Decision:** Moving to code generation plan

## Code generation plan, 2026-12-18T10:42:39Z
**Student said:** (continuing from approval)
**Done:** Wrote code-generation-plan.md with 5 parts and checkboxes
**Decision:** Awaiting approval to start coding

## Code generation plan approval, 2026-12-18T10:43:54Z
**Student said:** "approved, continue"
**Done:** Code generation plan approved
**Decision:** Starting implementation

## Code and test run, 2026-12-18T10:48:25Z
**Student said:** (continuing from approval)
**Done:** Implemented three functions, all tests pass
**Decision:** Awaiting student verification before moving to Finish

## Code and test run approval, 2026-12-18T10:51:32Z
**Student said:** "approved, continue"
**Done:** Student verified the implementation
**Decision:** Moving to Finish

## Finish, 2026-12-18T10:51:43Z

### Module 2: RAG over the handbook - COMPLETE

**What was built:**
Three functions that implement retrieval-augmented generation over the finance handbook:

1. **`split_into_rules()`** in `build_index.py` - Parses the handbook into 12 searchable rule passages, each with rule_id, title, text, and full_content for embedding.

2. **`search()`** in `handbook_search.py` - Finds the TOP_K (5) closest handbook passages to a question using vector similarity (cosine distance), returns them best-first with scores from 0 to 1.

3. **`found_rule_ids()`** in `handbook_search.py` - Filters Gemini's reply to keep only rule IDs that the search actually found, preventing hallucinated citations.

**How it works:**
When a user asks a question, the desk converts it to a vector embedding, searches the ChromaDB index for the most similar handbook rules, gives those rules to Gemini as context, and shows only the rules the search found as sources. This makes answers checkable: the finance team can verify every citation is real.

**Tests passed:**
- ✅ Unit tests: `6 passed, 1 skipped in 0.80s` (live test skipped)
- ✅ Index build: Completed with "Rules indexed: 12"
- ✅ Meal question: Cites FIN-001 correctly
- ✅ FIN-099 question: No citation for made-up rule (hallucination guard works)
- ✅ System checks: `8/8 checks passed`

**Files changed:**
- `build_index.py`: Added `split_into_rules()` implementation (45 lines)
- `handbook_search.py`: Added `search()` implementation (38 lines) and `found_rule_ids()` implementation (19 lines)

**Files not changed (as required):**
- Download and embedding logic in `build_index.py` (given, unchanged)
- `open_collection()` and `embed_question()` in `handbook_search.py` (given, unchanged)
- `handler.py`, `main.py`, `ui/` (given, unchanged)
- `tests/test_module2.py` (locked test file, unchanged)

**Guardrails verified:**
- G1: No API keys in the three functions (they use given helpers that handle API access)
- G2: Passage boundaries are strict (each rule's text stops at the next heading)
- G3: Only found IDs become sources (filtering uses only the passages parameter, no AI call)

**Success criteria met:**
1. ✅ `uv run pytest tests/test_module2.py` → `6 passed, 1 skipped in 0.80s`
2. ✅ `uv run build_index.py` → ends with "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` → cites FIN-001
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` → no citation for FIN-099
5. ✅ `uv run check.py` → `8/8 checks passed`

**Out of scope (as planned):**
No caching, no relevance threshold filtering, no query expansion, no re-ranking. These could improve search quality but are beyond this module's scope.

**Suggested enhancement (one line):**
Add a relevance threshold (e.g., score > 0.5) so the desk only uses passages that are reasonably similar to the question, rather than always returning TOP_K results even when they're unrelated.

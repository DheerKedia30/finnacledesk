# Execution Plan - Module 2: RAG over the handbook

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text)`

**What changes:** Replace the `NotImplementedError` with logic that:
- Uses `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- Extracts rule_id and title from each match
- Slices text between consecutive headings to get each rule's body
- Strips whitespace from body text
- Builds the four required dict fields: rule_id, title, text, full_content

**Why:** This parses the handbook into 12 separate passages for embedding and storage.

### 2. `handbook_search.py`
**Functions to implement:** `search(question)` and `found_rule_ids(reply, passages)`

**What changes:**

For `search()`:
- Call `embed_question(question)` to vectorize the question
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from the query response (ids, distances, metadatas)
- Build passage dicts with metadata fields plus calculated score
- Return passages sorted best first

For `found_rule_ids()`:
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Filter to keep only IDs that exist in `[p["rule_id"] for p in passages]`
- Deduplicate while preserving first-occurrence order
- Return the filtered list

**Why:** These implement semantic search and citation filtering, the core of RAG.

## Tests to Write

No new tests needed. The locked test file `tests/test_module2.py` already has comprehensive coverage:
- `test_the_handbook_splits_into_its_12_rules()` - validates split count and structure
- `test_each_rule_has_its_id_title_and_text()` - validates rule content boundaries
- `test_the_closest_rule_comes_first()` - validates search ranking
- `test_passages_are_best_first_with_all_their_fields()` - validates score calculation
- `test_only_rule_ids_the_search_found_are_kept()` - validates citation filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates end-to-end filtering

## Tests to Run

**Unit tests:**
```bash
uv run pytest tests/test_module2.py
```

**Index building:**
```bash
uv run build_index.py
```
Expected output: "Rules indexed: 12"

**Live queries:**
```bash
uv run ask.py "What is my meal limit?" --as E012
uv run ask.py "What does rule FIN-099 say?" --as E012
```

**Code quality:**
```bash
uv run check.py
```

## What We Will Not Do

- Change the given helper functions: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`
- Modify `handler.py` - it already integrates the search correctly
- Modify the locked test file `tests/test_module2.py`
- Change library versions (chromadb stays at 1.5.9)
- Add new dependencies
- Create additional test files (the existing tests are sufficient)
- Modify `main.py`, `ui/`, or other module files
- Add extra features like caching, relevance tuning, or query expansion (out of scope for Module 2)

## Work Units

**Unit 1:** Implement the three functions
1. `split_into_rules()` in `build_index.py`
2. `search()` in `handbook_search.py`
3. `found_rule_ids()` in `handbook_search.py`

This is a single, focused unit of work: three pure functions with clear inputs and outputs, fully covered by existing tests.

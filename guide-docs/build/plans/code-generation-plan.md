# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] Convert matches to a list to access them by index (for getting next heading position)
- [x] For each match, extract:
  - `rule_id` from group(1)
  - `title` from group(2)
  - Start position: end of current match (after the heading line)
  - End position: start of next match, or end of text if this is the last rule
- [x] Slice `text[start:end]` to get the rule body
- [x] Strip whitespace from the body
- [x] Build the dict with all four fields: rule_id, title, text, and full_content
- [x] Return the list of rule dicts

**Why this works:** The regex finds all headings and their positions. By iterating through matches and looking ahead to the next one, we can slice out exactly the text between consecutive headings. The last rule extends to the end of the file.

## Step 2: Implement `search()` in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Call `embed_question(question)` to get the question embedding (a list of floats)
- [x] Call `open_collection()` to get the ChromaDB collection object
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Check if results are empty; if so, return empty list
- [x] Extract the query response fields: `ids[0]`, `distances[0]`, `metadatas[0]` (ChromaDB returns nested lists)
- [x] Build a list of passage dicts by zipping together ids, distances, and metadatas
- [x] For each passage, calculate score: `max(0, min(1, 1 - distance))`
- [x] Include all metadata fields (rule_id, title, text, source) plus the calculated score
- [x] Return the list (already sorted best-first by ChromaDB)

**Why this works:** ChromaDB's query method returns passages sorted by increasing distance (closest first). We convert distance to similarity score using `1 - distance` and clamp to [0, 1]. The metadata contains all the rule information we need.

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build a set of rule IDs present in passages: `{p["rule_id"] for p in passages}`
- [x] Filter the found IDs to keep only those in the passages set
- [x] Deduplicate while preserving order: iterate through found IDs and add to result list only if not already present
- [x] Return the deduplicated, ordered list

**Why this works:** `findall()` extracts IDs in order of appearance. By filtering against the passages set, we ensure only real search results are included. Manual deduplication preserves first-occurrence order.

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all non-live tests pass (5 tests)
- [x] If any fail, debug and fix before proceeding

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Run live queries
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in the reply appear in citations
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (it's not a real rule)

## Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting or formatting issues if needed

## Step 8: Write test report
- [x] Document all test results with actual output quotes
- [x] Confirm all success criteria are met
- [x] Note any observations or edge cases discovered

## Implementation Notes

**ChromaDB query response format:** The query method returns a dict like:
```python
{
    "ids": [["id1", "id2", ...]],      # nested list
    "distances": [[0.1, 0.3, ...]],    # nested list
    "metadatas": [[{...}, {...}, ...]] # nested list
}
```
We access `[0]` on each to get the first (and only) query's results.

**Regex patterns already defined:**
- `RULE_ID_PATTERN` in build_index.py: matches `### **FIN-001 Title**` format
- `RULE_ID` in handbook_search.py: matches any `XXX-NNN` pattern in text

**Error handling:** The given functions handle collection errors, so we focus on correct data processing. If the collection is empty or query fails, returning an empty list is appropriate.

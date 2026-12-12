# Requirements - Module 2: RAG over the handbook

## Goal

Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions from the company handbook instead of Gemini's general knowledge. The desk must show only handbook rules that the search actually found as sources, never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into rules
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook markdown and returns a list of 12 rule dictionaries, one per rule, in handbook order. Each rule dict contains:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's body content (from after the heading to the next heading or end of file), with leading/trailing whitespace stripped
- `full_content`: The formatted text for embedding, `f"{rule_id} {title}\n\n{text}"`

The function uses the given `RULE_ID_PATTERN` regex to find headings like `### FIN-001 Meals`. Each rule's text ends where the next rule's heading begins.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass.

### FR2: Search for closest passages
`search(question)` in `handbook_search.py` finds the TOP_K (5) handbook passages most similar to the question by semantic meaning. It:
1. Calls `embed_question(question)` to get the question's embedding vector
2. Calls `open_collection()` to get the ChromaDB collection
3. Queries the collection with the question vector
4. Returns a list of passage dicts, best match first, each with:
   - `rule_id`, `title`, `text`, `source`: from the passage's metadata
   - `score`: similarity from 0 to 1, calculated as `max(0, min(1, 1 - distance))` where distance is the cosine distance ChromaDB returns

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass.

### FR3: Filter citations to real rule IDs
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs from the Gemini reply and returns only those that appear in the search results, in the order the reply first mentions them. It:
1. Scans the reply for all rule IDs matching the pattern `[A-Z]+-\d{3}` (case-sensitive)
2. Filters to keep only IDs present in the passages list
3. Deduplicates, keeping first occurrence order
4. Returns the filtered, ordered list

This ensures made-up rule IDs like FIN-099 are never shown as sources if the search didn't find them.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` pass.

## Guardrails

### GR1: No invented sources
The desk must never cite a rule ID that the handbook search didn't find. `found_rule_ids()` acts as a filter: even if Gemini invents FIN-099, it won't appear in the citations list unless the search actually returned it.

**How enforced:** `found_rule_ids()` checks each ID against the passages list before including it in the return value.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` verifies FIN-099 (not in search results) is excluded from citations even when Gemini mentions it.

### GR2: Complete rule separation
Each rule's text must include only its own content, not content from adjacent rules. If FIN-001's text contains "FIN-003" references, those belong to FIN-003, not FIN-001.

**How enforced:** `split_into_rules()` stops each rule's text at the start of the next heading, using the positions found by `RULE_ID_PATTERN`.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains "2,500" (its own content) but not "FIN-003" (the next rule's heading).

### GR3: Score validity
Search scores must be in the range [0, 1] where 1 means perfect match and 0 means completely dissimilar. Invalid scores could mislead the confidence calculation in `handler.py`.

**How enforced:** `search()` clamps the calculated score using `max(0, min(1, 1 - distance))`.

**Test:** `test_passages_are_best_first_with_all_their_fields()` verifies all scores satisfy `0.0 <= s <= 1.0`.

## Testing Strategy

**Unit tests (offline):** `tests/test_module2.py` uses a saved handbook copy, fake embeddings, and ephemeral ChromaDB collections. No API key needed. Tests run with `uv run pytest tests/test_module2.py`.

**Integration test (index building):** `uv run build_index.py` with a real API key must end with "Rules indexed: 12", confirming the handbook splits correctly and all rules are stored.

**End-to-end tests (live queries):** 
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001 and list only rules the reply actually names
- `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099 (not a real rule)

**Code quality:** `uv run check.py` must pass (linting and formatting).

## Success Criteria

1. All tests in `tests/test_module2.py` pass (except the live test, which is skipped without RUN_LIVE=1)
2. Building the index produces exactly 12 rules
3. Live queries cite only real, found rule IDs
4. Code quality checks pass
5. No changes to given functions or locked test file

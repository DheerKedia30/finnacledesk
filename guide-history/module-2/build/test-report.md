# Test Report - Module 2: RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✓ All 6 tests passed, 1 skipped (live test)

**Output:**
```
======================= 6 passed, 1 skipped in 2.56s =======================
```

**Tests passed:**
1. `test_the_handbook_splits_into_its_12_rules` - Verified handbook splits into exactly 12 rules with valid rule IDs
2. `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 contains "2,500" but not "FIN-003", confirming proper text boundaries
3. `test_the_closest_rule_comes_first` - Verified search returns FIN-003 first when query embedding matches it
4. `test_passages_are_best_first_with_all_their_fields` - Verified passages sorted by decreasing score, all scores in [0,1], all required fields present
5. `test_only_rule_ids_the_search_found_are_kept` - Verified FIN-099 filtered out, only FIN-001 kept
6. `test_a_made_up_rule_is_never_shown_as_a_source` - Verified end-to-end: FIN-099 in reply but not in citations

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✓ Successfully indexed 12 rules

**Final output:**
```
  - Rules indexed: 12
```

**Observations:**
- Downloaded handbook: 3,916 characters
- Generated 12 embeddings using Gemini (embedding-2 model)
- Stored in ChromaDB with cosine distance metric
- Index saved to `chroma_data/` directory

## Live Query Tests

### Test 1: Meal limit question (should cite FIN-001)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ FIN-001 cited correctly

**Reply excerpt:**
```
Based on rule FIN-001, your meal limit (the whole bill) depends on your grade...
* Grade 1: ₹1,500  
* Grade 2: ₹2,000  
* Grade 3: ₹2,500
```

**Citations:**
```json
{
  "id": "FIN-001",
  "title": "Meals",
  "score": 0.71
}
```

**Confidence:** `verified` with score 0.71

**Verification:** Only FIN-001 appears in citations, matching what the reply mentions. No invented rules.

### Test 2: Made-up rule question (should not cite FIN-099)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✓ FIN-099 correctly excluded from citations

**Reply:**
```
The provided handbook passages do not cover rule FIN-099. Please ask the Finance team.
```

**Citations:** None (empty list)

**Confidence:** `unsure` with note "The answer cites no handbook rule."

**Verification:** Even though the question mentions FIN-099, it doesn't appear in citations because the search never found it. The desk correctly indicates the rule is not in the handbook.

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** ✓ All 8 checks passed

**Checks passed:**
1. PASS: All .env settings have values
2. PASS: GET / returns the chat page
3. PASS: GET /api/employees returns staff list
4. PASS: POST /api/chat returns reply, steps, usage
5. PASS: Gemini answers test question
6. PASS: LangSmith tracing is configured
7. PASS: handle() returns a reply
8. PASS: Handbook index exists

**Final result:** `Results: 8/8 checks passed`

## Summary

All success criteria met:

1. ✅ Unit tests pass: `6 passed, 1 skipped in 2.56s`
2. ✅ Index building succeeds: "Rules indexed: 12"
3. ✅ Meal query cites FIN-001 only
4. ✅ FIN-099 query shows no citation for the fake rule
5. ✅ Code quality checks: 8/8 passed

## Implementation Notes

**How RAG works in this implementation:**

1. **Indexing phase** (`build_index.py`):
   - `split_into_rules()` parses markdown using regex to find rule headings
   - Each rule becomes one passage with its own embedding
   - Embeddings are vectors (768 dimensions from Gemini) representing semantic meaning
   - ChromaDB stores vectors with cosine distance metric

2. **Search phase** (`handbook_search.py`):
   - `embed_question()` turns the question into the same vector space
   - `search()` queries ChromaDB for the TOP_K (5) closest vectors
   - Cosine distance measures how similar two vectors are (0 = identical direction)
   - Score = 1 - distance, so higher score means more similar

3. **Citation filtering** (`found_rule_ids()`):
   - Extracts rule IDs from Gemini's reply using regex
   - Filters to keep only IDs that appear in the search results
   - This prevents hallucinated rules (like FIN-099) from appearing as sources

**Edge cases handled:**
- Empty search results return empty list (not an error)
- Scores clamped to [0, 1] even if distance calculation is off
- Duplicate rule IDs in reply deduplicated while preserving order
- Last rule in handbook extends to end of file (no special delimiter needed)

# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include the heading line itself in the `text` field, or only the content after the heading?

**Options:**
- A) Include the heading in `text` (e.g., "### FIN-001 Meals\n\nA meal for...")
- B) Only the content after the heading (e.g., "A meal for...") ✓ **Recommended**
- C) Other (please describe)

**Reasoning:** The test expects `full_content = f"{rule_id} {title}\n\n{text}"`, which suggests the heading is reconstructed separately, so `text` should contain only the body content.

[Answer]: B

---

## Question 2: Whitespace handling in rule text
How should we handle leading/trailing whitespace in each rule's text field?

**Options:**
- A) Keep all whitespace exactly as it appears
- B) Strip leading and trailing whitespace ✓ **Recommended**
- C) Normalize all whitespace (collapse multiple spaces/newlines)
- D) Other (please describe)

**Reasoning:** The docstring says "with spaces trimmed", and clean text makes for better embeddings and display.

[Answer]: B
 
---

## Question 3: Search score boundary enforcement
When calculating score = 1 - distance, what should we do if the result falls outside [0, 1]?

**Options:**
- A) Clamp to [0, 1] using max(0, min(1, score)) ✓ **Recommended**
- B) Raise an error if out of bounds
- C) Return the raw value
- D) Other (please describe)

**Reasoning:** The requirement says "kept between 0 and 1". Cosine distance should be [0, 2] but clamping handles any edge cases.

[Answer]: A

---

## Question 4: Rule ID extraction in found_rule_ids()
When scanning the reply for rule IDs, should we match case-insensitively (e.g., "fin-001" matches "FIN-001")?

**Options:**
- A) Case-sensitive only (FIN-001 matches, fin-001 doesn't) ✓ **Recommended**
- B) Case-insensitive (both match)
- C) Other (please describe)

**Reasoning:** The handbook uses uppercase IDs consistently (FIN-001, AUTO-001), and Gemini should cite them correctly. The given `RULE_ID` pattern uses `[A-Z]+` which is case-sensitive.

[Answer]: A

---

## Question 5: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also FIN-001 covers Y."), should we return it once or multiple times?

**Options:**
- A) Return each ID only once ✓ **Recommended**
- B) Return duplicates in order of appearance
- C) Other (please describe)

**Reasoning:** The function returns "rule IDs... in the order the reply first names them", which implies deduplication with first-occurrence order preserved.

[Answer]: A

---

## Question 6: Empty search results
If the handbook search returns no passages (edge case with a corrupted index), how should search() behave?

**Options:**
- A) Return an empty list ✓ **Recommended**
- B) Raise an exception
- C) Return a default passage indicating no results
- D) Other (please describe)

**Reasoning:** The handler already handles empty passage lists gracefully by falling back to general Gemini context. An empty list is clean and simple.

[Answer]: A

---

## Assumptions

1. **Rule heading format:** All rules follow the pattern `### **RULE-ID Title**` or the cleaned version `### RULE-ID Title` after `clean_markdown()` runs.

2. **Last rule handling:** The last rule's text extends to the end of the handbook text, with no special delimiter needed.

3. **Chroma query format:** The collection's `query()` method returns a dict with keys like `ids`, `distances`, `metadatas`, `documents` (standard ChromaDB 1.5.9 format).

4. **TOP_K constant:** We use the given `TOP_K = 5` from `handbook_search.py` without modification.

5. **No network calls in tests:** All three functions are pure data processing (no API calls), so they're fully testable offline.

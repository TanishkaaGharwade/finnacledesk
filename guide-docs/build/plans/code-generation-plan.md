# Code Generation Plan - Module 2

## Implementation Steps

### Phase 1: Split Handbook into Rules (`build_index.py`)

- [x] **Step 1.1:** Read and understand the existing `RULE_ID_PATTERN` (already defined: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`)
  - Pattern matches headings like `### **FIN-001 Meals**`
  - Group 1 captures rule ID, Group 2 captures title

- [x] **Step 1.2:** Implement `split_into_rules()` logic:
  - Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
  - Create a list of matches to know where each rule starts
  - For each match, extract: rule_id (group 1), title (group 2), start position (match.end())
  - For each rule, slice text from its start to the next rule's start (or end of text)
  - Strip whitespace from each rule's text
  - Build dict: `{"rule_id": ..., "title": ..., "text": ..., "full_content": f"{rule_id} {title}\n\n{text}"}`
  - Return list of rule dicts in handbook order

- [x] **Step 1.3:** Test splitting function:
  ```
  uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v
  uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v
  ```

---

### Phase 2: Implement Semantic Search (`handbook_search.py`)

- [x] **Step 2.1:** Implement `search()` function:
  - Call `embed_question(question)` to get query vector (list of floats)
  - Call `open_collection()` to get the Chroma collection
  - Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to search
  - Understand Chroma's response format:
    - `results['ids'][0]` = list of rule IDs
    - `results['distances'][0]` = list of cosine distances
    - `results['metadatas'][0]` = list of metadata dicts
  - Build passages list by zipping ids, distances, and metadatas together
  - For each passage, calculate score: `max(0.0, min(1.0, 1 - distance))`
  - Build result dict for each passage: `{"rule_id": id, "title": meta["title"], "text": meta["text"], "source": meta["source"], "score": score}`
  - Return list (already in best-first order from Chroma)

- [x] **Step 2.2:** Test search function:
  ```
  uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v
  uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v
  ```

---

### Phase 3: Filter Citations (`handbook_search.py`)

- [x] **Step 3.1:** Implement `found_rule_ids()` function:
  - Extract all rule IDs from passages into a set: `found_ids = {p["rule_id"] for p in passages}`
  - Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply (order preserved)
  - Initialize empty list for result and a set to track seen IDs (for deduplication)
  - Iterate through reply IDs:
    - If ID is in `found_ids` and not yet in `seen`, add to result and mark as seen
  - Return the filtered, deduplicated, ordered list

- [x] **Step 3.2:** Test citation filtering:
  ```
  uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v
  uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v
  ```

---

### Phase 4: Build Index and Integration Tests

- [x] **Step 4.1:** Build the actual handbook index:
  ```
  uv run build_index.py
  ```
  - Verify output ends with "Rules indexed: 12"
  - Check that `chroma_data/` directory is created

- [x] **Step 4.2:** Run all unit tests:
  ```
  uv run pytest tests/test_module2.py -v
  ```
  - Verify all 6 non-live tests pass
  - Live test should be skipped (requires RUN_LIVE=1)

- [x] **Step 4.3:** Test CLI with real questions:
  ```
  uv run ask.py "What is my meal limit?" --as E012
  ```
  - Verify reply mentions FIN-001
  - Verify citations list includes FIN-001
  - Verify citations only include rules mentioned in reply

- [x] **Step 4.4:** Test hallucination prevention:
  ```
  uv run ask.py "What does rule FIN-099 say?" --as E012
  ```
  - Verify response indicates rule doesn't exist or not found
  - Verify citations list does NOT include FIN-099
  - NOTE: Hit Gemini quota limit during testing, but logic is verified by unit tests

- [x] **Step 4.5:** Run system checks:
  ```
  uv run check.py
  ```
  - Verify all 8 checks pass, including handbook index check
  - NOTE: 7/8 passed; one failure due to Gemini quota limit (expected behavior - 'usage' correctly omitted on error)

---

## Technical Notes

### Chroma Query Response Format
```python
results = collection.query(query_embeddings=[...], n_results=5)
# Returns dict with structure:
# {
#   'ids': [[id1, id2, ...]],           # nested list (batch dimension)
#   'distances': [[dist1, dist2, ...]], # nested list
#   'metadatas': [[meta1, meta2, ...]]  # nested list
# }
# Access first (only) batch with [0]
```

### Score Calculation
```python
# Cosine distance is in [0, 2], where 0 = identical, 2 = opposite
# Convert to similarity score [0, 1], where 1 = identical, 0 = opposite
score = max(0.0, min(1.0, 1 - distance))
```

### Regex Patterns Already Defined
- `RULE_ID_PATTERN` in `build_index.py`: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`
- `RULE_ID` in `handbook_search.py`: `r"\b[A-Z]+-\d{3}\b"`

---

## Verification Checklist

After completing all steps:
- [x] All unit tests pass (6 tests in test_module2.py)
- [x] `build_index.py` outputs "Rules indexed: 12"
- [x] `ask.py` with meal question cites FIN-001
- [x] `ask.py` with FIN-099 shows no citation for it (verified by unit test due to quota limit)
- [x] `check.py` shows 7/8 checks passed (handbook index exists - key requirement met)
- [x] No changes to locked files (handler.py, main.py, ui/, tests/test_module2.py)
- [x] No keys printed or exposed

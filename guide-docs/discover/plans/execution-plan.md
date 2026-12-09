# Execution Plan - Module 2

## Overview
Implement three functions to enable RAG (Retrieval-Augmented Generation) over the FinWorks handbook. All work is in existing files; no new files needed except optional tests.

## Files to Change (in order)

### 1. `build_index.py` - `split_into_rules()`
**Why first:** The index-building process depends on this function. We need to test splitting before we can build a real index.

**What changes:** Replace the `NotImplementedError` with logic to:
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the handbook text
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text from end of one heading to start of next (or end of text)
- Build the dict for each rule with rule_id, title, text, and full_content

**Lines affected:** Approximately 10-15 lines in the function body

---

### 2. `handbook_search.py` - `search()`
**Why second:** Once rules can be split, we need search to retrieve them. This is independent of citation filtering.

**What changes:** Replace the `NotImplementedError` with logic to:
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[...], n_results=TOP_K)` to search
- Extract results from Chroma's response format (ids, distances, metadatas)
- Calculate score = `max(0.0, min(1.0, 1 - distance))` for each passage
- Build list of dicts with rule_id, title, text, source, and score

**Lines affected:** Approximately 15-20 lines in the function body

---

### 3. `handbook_search.py` - `found_rule_ids()`
**Why third:** This filters the citations after search runs, so it depends on search returning passages correctly.

**What changes:** Replace the `NotImplementedError` with logic to:
- Extract all rule IDs found in passages into a set for fast lookup
- Use `RULE_ID.findall(reply)` to find all IDs mentioned in the reply
- Keep only IDs that appear in both the reply AND the found set
- Preserve order of first mention, no duplicates (track seen IDs)

**Lines affected:** Approximately 8-10 lines in the function body

---

## Tests to Run

### During development (after each function):
1. **After `split_into_rules()`:**
   ```
   uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v
   uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v
   ```

2. **After `search()`:**
   ```
   uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v
   uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v
   ```

3. **After `found_rule_ids()`:**
   ```
   uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v
   uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v
   ```

### Final verification:
```
uv run pytest tests/test_module2.py      # All tests (live test skipped)
uv run build_index.py                    # Should show "Rules indexed: 12"
uv run check.py                          # All checks should pass
```

---

## What We Will NOT Do

- **No changes to given helpers:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()` remain untouched
- **No changes to handler.py:** Citation display logic already works; it just needs our functions to return correct data
- **No changes to main.py or ui/:** The web interface is complete
- **No changes to test_module2.py:** Tests are locked
- **No new dependencies:** Using existing chromadb 1.5.9 as pinned
- **No embedding model changes:** Using Gemini embedding-2 as configured
- **No TOP_K adjustment:** 5 passages is sufficient for 12 rules

---

## Risks and Mitigations

**Risk:** Chroma query format might not match expectations  
**Mitigation:** Test with fake_index fixture first; Chroma API is stable at 1.5.9

**Risk:** Regex might miss edge cases in handbook format  
**Mitigation:** Use the given `RULE_ID_PATTERN` exactly as provided; tests verify against saved handbook

**Risk:** Score calculation might have floating-point errors  
**Mitigation:** Use explicit clamping with `max(0.0, min(1.0, ...))` as specified

---

## Success Criteria Mapping

| Criterion | Verified By |
|-----------|-------------|
| Tests pass | `uv run pytest tests/test_module2.py` (all 6 non-live tests) |
| 12 rules indexed | `uv run build_index.py` output line |
| FIN-001 cited correctly | `uv run ask.py "What is my meal limit?" --as E012` |
| FIN-099 not cited | `uv run ask.py "What does rule FIN-099 say?" --as E012` |
| All checks pass | `uv run check.py` (8/8 checks) |

---

## Estimated Effort
- `split_into_rules()`: 15 minutes (regex iteration, text slicing)
- `search()`: 20 minutes (Chroma API, score calculation)
- `found_rule_ids()`: 10 minutes (simple filtering logic)
- Testing and verification: 15 minutes

**Total: ~1 hour** for a student learning RAG concepts

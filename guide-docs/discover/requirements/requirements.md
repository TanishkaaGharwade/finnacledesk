# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions from the actual FinWorks handbook instead of Gemini's general knowledge. The system finds the most relevant handbook rules using semantic search (embeddings), gives them to Gemini as context, and shows only verified sources—never made-up rule IDs.

## Functional Requirements

### FR-1: Split handbook into searchable rules
**What:** Parse the handbook text into 12 individual rule passages, each with its rule_id (e.g., "FIN-001"), title (e.g., "Meals"), text (the rule's content), and full_content (formatted for embedding: `"{rule_id} {title}\n\n{text}"`).

**How:** Use the given `RULE_ID_PATTERN` to find headings like `### **FIN-001 Meals**`. Each rule's text runs from the end of its heading to the start of the next rule heading (or end of handbook), so no rule swallows the next one.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify we get exactly 12 rules, each with the correct boundaries (FIN-001 includes "2,500" but not "FIN-003").

---

### FR-2: Search for closest matching rules
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked best-first by semantic similarity, each with a score from 0 to 1.

**How:** Embed the question using `embed_question()`, query the Chroma collection via `open_collection()`, and convert Chroma's cosine distance to a score: `max(0.0, min(1.0, 1 - distance))`. Higher score means closer match.

**Test:** `test_the_closest_rule_comes_first()` verifies FIN-003 ranks first for "How many days do I have to claim?" with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms passages are sorted by descending score with all required fields (rule_id, title, text, source, score).

---

### FR-3: Filter citations to only found rules
**What:** Extract rule IDs that the reply mentions AND that the search actually found, in the order the reply first mentions them (each ID once).

**How:** Plain Python regex matching using the given `RULE_ID` pattern (`\b[A-Z]+-\d{3}\b`). Cross-check against passages list. No AI call—deterministic code ensures consistency.

**Why:** Gemini can hallucinate rule IDs (like FIN-099) or misremember which rules it cited. Code validation ensures only real, found rules become sources.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies FIN-099 is filtered out even when mentioned. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms end-to-end that citations list excludes hallucinated IDs.

---

## Guardrails

### GR-1: Never show hallucinated sources
**Risk:** If Gemini mentions a non-existent rule (e.g., FIN-099) and we show it as a citation, the finance team might waste time looking for it, or worse, trust incorrect information.

**Prevention:** `found_rule_ids()` uses plain Python to check every rule ID in the reply against the passages the search returned. Only IDs that appear in both lists become citations. No AI involvement = no hallucination risk.

**Verification:** `test_a_made_up_rule_is_never_shown_as_a_source()` and success criterion #4 (`ask.py` with FIN-099 shows no citation).

---

### GR-2: Preserve rule boundaries
**Risk:** If a rule's text includes the next rule's content, embeddings become polluted and search results misleading.

**Prevention:** `split_into_rules()` stops each rule's text at the next heading match (using `RULE_ID_PATTERN`), ensuring clean boundaries.

**Verification:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text contains its own limits ("2,500") but NOT the next rule ("FIN-003").

---

### GR-3: Handle missing index gracefully
**Risk:** If `search()` runs before the index is built, cryptic errors confuse users.

**Prevention:** The given `open_collection()` raises a clear `FileNotFoundError` with message "The handbook index is missing. Please run: uv run build_index.py". `search()` does not catch this error—it propagates to the user immediately.

**Verification:** Manual test: attempt `ask.py` before running `build_index.py` shows the clear error message.

---

### GR-4: Score normalization
**Risk:** Floating-point arithmetic can produce scores slightly outside [0, 1] range, breaking UI assumptions or comparisons.

**Prevention:** Clamp scores: `max(0.0, min(1.0, 1 - distance))`.

**Verification:** `test_passages_are_best_first_with_all_their_fields()` checks all scores satisfy `0.0 <= s <= 1.0`.

---

## Testing Strategy

1. **Unit tests (locked):** `tests/test_module2.py` uses fake embeddings and throwaway Chroma collection—no API key needed. Tests verify splitting logic, search ranking, and citation filtering in isolation.

2. **Integration test (live, optional):** `test_live_the_meal_question_finds_fin_001()` uses real Gemini embeddings and the actual index, run only with `RUN_LIVE=1`.

3. **CLI acceptance tests:** Success criteria #3 and #4 test end-to-end via `ask.py` to verify correct citations for real questions.

4. **System check:** `check.py` includes `check_handbook_index()` to verify the index exists before other tests run.

---

## Out of Scope

- Multi-turn conversation context (Module 3)
- Embedding model changes (using Gemini as given)
- UI changes (handler already displays citations)
- Performance optimization (TOP_K=5 is sufficient for 12 rules)
- Alternative distance metrics (cosine is standard for text embeddings)

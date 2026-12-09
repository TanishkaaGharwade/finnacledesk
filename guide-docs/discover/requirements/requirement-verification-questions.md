# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, should the rule's text include:
- A) Only the paragraph immediately after the heading
- B) Everything from the end of the heading to the start of the next rule heading (including sub-sections like "AUTO-001 conditions")
- C) Everything until a horizontal line or major section break
- D) Other (please describe)

**Recommended:** B - The tests show FIN-001 should include "2,500" (the limits table) but NOT "FIN-003", meaning text runs until the next rule heading.

[Answer]: B - A rule's text runs from the end of its heading (found with the given RULE_ID_PATTERN) to the next rule heading, or to the end of the handbook, so it never runs into the next rule. This ensures each rule is complete but doesn't swallow the next one. 

---

## Question 2: Score clamping
Should the similarity score (1 - cosine_distance) be:
- A) Kept exactly as calculated, even if negative due to floating-point errors
- B) Clamped to [0.0, 1.0] using max(0.0, min(1.0, score))
- C) Left as-is; negative scores are impossible with cosine distance
- D) Other (please describe)

**Recommended:** B - The requirement says "kept between 0 and 1" to handle edge cases safely.

[Answer]: B - The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1 using max(0.0, min(1.0, score)), so a higher score always means a closer match. This guards against any floating-point edge cases. 

---

## Question 3: Rule ID matching in found_rule_ids()
When extracting rule IDs from the reply, should we:
- A) Match only standalone rule IDs (word boundaries: \bFIN-001\b)
- B) Match IDs anywhere, even inside words like "subFIN-001text"
- C) Use a more complex pattern to handle variations
- D) Other (please describe)

**Recommended:** A - The given RULE_ID pattern in handbook_search.py uses word boundaries (\b), which is standard for identifiers.

[Answer]: A - Match only standalone rule IDs with word boundaries (\bFIN-001\b) to match the given RULE_ID pattern exactly. This ensures we find "FIN-001" but not "subFIN-001text", and matches are case-sensitive (uppercase only: [A-Z]+-\d{3}). 

---

## Question 4: Order of rule IDs in found_rule_ids()
If the reply mentions "FIN-001, FIN-003, then FIN-001 again", should we return:
- A) ["FIN-001", "FIN-003", "FIN-001"] - all occurrences in order
- B) ["FIN-001", "FIN-003"] - unique IDs in first-mention order
- C) ["FIN-003", "FIN-001"] - sorted by passage relevance score
- D) Other (please describe)

**Recommended:** B - The docstring says "in the order the reply first names them", implying unique IDs in order of first mention.

[Answer]: B - found_rule_ids() is plain Python with no AI call: each ID once, in the order the reply first names it, and only IDs the search returned. Why: a made-up rule ID like FIN-099 can never become a source. The AI can be wrong about which rules it cited, and a check in code gives the same result every time. 

---

## Question 5: Empty result handling
If no rules match the question (empty passages list), should search() return:
- A) An empty list []
- B) A list with a placeholder message
- C) Raise an exception
- D) Other (please describe)

**Recommended:** A - Standard search behavior; handler.py already handles empty passages gracefully.

[Answer]: A - Return an empty list when the search finds nothing (zero matches for the question). If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so you see it immediately. 

---

## Question 6: Full content format
For full_content that gets embedded, should it be:
- A) f"{rule_id} {title}\n\n{text}" exactly as the docstring specifies
- B) f"### {rule_id} {title}\n\n{text}" to preserve the heading format
- C) Just the text, without ID and title
- D) Other (please describe)

**Recommended:** A - The docstring is explicit: `full_content = f"{rule_id} {title}\n\n{text}"`. This gives the embedder both the metadata and content.

[Answer]: A - Use f"{rule_id} {title}\n\n{text}" exactly as the docstring specifies. This gives the embedding model both the rule identifier (for semantic matching) and the full text content, improving search relevance. 

---

## Assumptions

1. **Handbook structure is consistent**: All rules follow the pattern `### **RULE-ID Title**` with RULE_ID_PATTERN matching correctly.

2. **Chroma distance metric**: The collection uses cosine distance (as set in build_index.py), so distances are in [0, 2] and score = 1 - distance.

3. **TOP_K limit**: search() returns at most TOP_K=5 passages, as defined in handbook_search.py.

4. **Case sensitivity**: Rule IDs are always uppercase (e.g., FIN-001), matching the pattern [A-Z]+-\d{3}.

5. **Test isolation**: Tests use a fake embedder and throwaway collection, so our functions don't need to handle API errors during testing.

6. **Reply format**: Gemini's reply is plain text; rule IDs appear as-is (e.g., "FIN-001") without special formatting.

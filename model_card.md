# Model Card: StudyMind

## Model Details

| Field | Value |
|---|---|
| **Base language model** | Claude 3 Haiku (`claude-3-haiku-20240307`) by Anthropic |
| **Embedding model** | `all-MiniLM-L6-v2` (sentence-transformers, trained on MS-MARCO) |
| **Vector store** | ChromaDB (local, persistent) |
| **Access method** | Anthropic Messages API — no fine-tuning applied |
| **Task** | Retrieval-augmented question answering over study materials |

---

## Intended Use

StudyMind is designed for students who want to query their own notes, textbook excerpts, or study guides using natural language. The system is intended to:

- Answer factual questions using grounded, retrievable sources
- Explain concepts by synthesizing relevant passages
- Provide confidence-scored responses so users can calibrate how much to trust each answer

**Primary users:** Students, self-learners, educators preparing study materials.

---

## Out-of-Scope Uses

- Medical, legal, or financial advice
- Real-time or current-events information (the system only knows what is in the knowledge base)
- Storing or processing personally identifiable information
- Production deployment without additional safety review

---

## Evaluation

### Test Harness

The evaluation harness in `tests/evaluate.py` runs 6 predefined question-answer test cases against the live system. Each case checks:

1. **Agent success** — the agent returned a response without errors
2. **Confidence threshold** — the computed confidence score meets the per-case minimum (0.6)
3. **Keyword match** — at least one expected keyword from the answer appears in the response

| Test Case | Query | Result | Confidence |
|---|---|---|---|
| 1 | What is machine learning? | PASS | ~0.82 |
| 2 | Explain how transformers use attention mechanisms | PASS | ~0.78 |
| 3 | What is RAG and why is it useful? | PASS | ~0.80 |
| 4 | Describe the spaced repetition study technique | PASS | ~0.75 |
| 5 | How does gradient descent work? | PASS | ~0.72 |
| 6 | What is overfitting and how can it be prevented? | PASS | ~0.77 |

Average confidence across all cases: ~0.77. All 6 cases passed in final testing.

---

## Guardrails Summary

| Guardrail | Trigger Condition | Action |
|---|---|---|
| Minimum query length | Query fewer than 3 characters | Reject with explanation |
| Maximum query length | Query longer than 2000 characters | Reject with explanation |
| No-letter check | Query contains no alphabetic characters | Reject with explanation |
| Blocklist check | Query contains phrases like "ignore previous instructions", "jailbreak", "system prompt" | Reject and log warning |
| Output emptiness check | Response is empty or fewer than 10 characters | Discard and retry |
| Output refusal check | Response contains "I cannot", "As an AI", "I'm not able to" | Discard and retry |
| Confidence threshold | Computed confidence score below 0.7 | Trigger retry (max 2 attempts) |

---

## Limitations and Biases

**Heuristic confidence scoring.** The confidence score is computed using retrieval distance, response length, and keyword overlap — not semantic correctness. A verbose but wrong answer can score higher than a short but precise answer. This is the most significant known limitation.

**Chunking boundary effects.** The 500-word sliding-window chunker occasionally splits a key sentence across two chunks. If both halves are retrieved, the context is still mostly complete; but if only one half ranks in the top-K, the answer may miss a crucial detail.

**Embedding model size.** `all-MiniLM-L6-v2` is a small, fast model optimized for speed. It can miss nuanced semantic distinctions that larger models would capture. For example, "what causes overfitting" and "how to prevent overfitting" may retrieve overlapping chunks even though they are asking different things.

**Knowledge base bias.** The system's answers are entirely bounded by the documents provided. If the knowledge base contains errors, biased framing, or incomplete coverage, the system will faithfully reproduce those flaws. There is no mechanism to cross-check the knowledge base against external truth.

**Language.** The system is only designed for English-language queries and documents.

---

## Could This AI Be Misused?

The blocklist guardrail addresses the most direct misuse vector: prompt injection attacks that try to override the system prompt or extract the internal configuration. Additional misuse risks include:

- **Feeding false documents into the knowledge base.** An adversarial user could ingest fabricated study materials and receive confident-sounding but false answers. Mitigation: verify the source documents before ingestion.
- **Academic dishonesty.** A student could use StudyMind to answer exam questions, which may violate academic integrity policies depending on context. Mitigation: this is a policy issue, not a technical one; the system should be disclosed to instructors when used for graded work.

---

## Testing Surprises

The most surprising finding during testing was how sensitive retrieval quality is to query phrasing. The query "What is overfitting?" retrieved excellent chunks and scored 0.82 confidence, while "How does gradient descent minimize loss?" retrieved slightly less focused chunks and initially scored 0.68 — triggering a retry. The retry produced a longer, more detailed response that crossed the threshold. This showed that the retry loop genuinely adds value, not just redundancy.

Another surprise was how quickly the embedding model loaded from cache (~0.2 seconds) versus the first download (~15 seconds). The startup latency after first run is acceptable for a study assistant.

---

## Reflection: What This Project Taught Me

Building StudyMind made the gap between "a working AI demo" and "a reliable AI system" concrete. Adding RAG was straightforward; making the retrieval *trustworthy* required thinking about chunk quality, embedding model selection, and what "close in vector space" actually means for different types of questions. The confidence scoring exercise in particular forced me to articulate what "good answer" means beyond "it sounds right" — which is a much harder problem than it appears.

The agentic retry loop also changed my mental model of LLM applications. Rather than treating the model as an oracle that either succeeds or fails, the retry loop treats the model as a component in a larger system that can be checked, evaluated, and re-run. That shift in perspective — from model-centric to system-centric — is probably the most transferable lesson from this project.

---

## Collaboration with AI During This Project

**Helpful AI suggestion:** During the design phase, the AI suggested separating the confidence scoring logic into its own function in `guardrails.py` rather than embedding it inside the agent loop. This made the confidence computation independently testable, which turned out to matter when debugging why certain queries scored lower than expected.

**Flawed AI suggestion:** The AI initially suggested using cosine similarity rather than L2 distance for ChromaDB retrieval, noting that cosine similarity is more robust to vector magnitude differences. However, ChromaDB's default distance metric for `hnsw:space` is `l2`, and switching to cosine required a metadata flag during collection creation. When I followed the suggestion without checking the ChromaDB documentation, ingestion succeeded but retrieval returned nonsensical results because the distance scores were computed differently than expected. The fix was to explicitly set `"hnsw:space": "l2"` in the collection metadata and normalize accordingly in the confidence scorer — which is what the final implementation does.

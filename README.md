# StudyMind: AI-Powered Study Assistant

StudyMind is a retrieval-augmented generation (RAG) system that answers students' questions using their own study materials. Instead of relying solely on a language model's pretrained knowledge, StudyMind first retrieves the most relevant passages from a local knowledge base, then uses Claude to generate a grounded, accurate answer — with confidence scoring and automatic retries built in.

---

## Demo Walkthrough

A step-by-step terminal walkthrough showing the full system running end-to-end.

---

### Step 1 — Ingest study documents into the knowledge base

```
$ python main.py ingest --data-dir ./data/sample_docs

2026-04-27 09:12:32 | INFO | studymind.ingestion | Loaded document: study_techniques.txt (4777 chars)
2026-04-27 09:12:32 | INFO | studymind.ingestion | Loaded document: nlp_basics.txt (3502 chars)
2026-04-27 09:12:32 | INFO | studymind.ingestion | Loaded document: rag_systems.txt (3763 chars)
2026-04-27 09:12:32 | INFO | studymind.ingestion | Loaded document: ai_fundamentals.txt (3277 chars)
2026-04-27 09:12:32 | INFO | studymind.ingestion | Loading embedding model: all-MiniLM-L6-v2
2026-04-27 09:12:45 | INFO | studymind.ingestion | Embedding 7 chunks...
2026-04-27 09:12:45 | INFO | studymind.ingestion | Ingested 7 chunks into 'studymind'

Done. Collection now contains 7 chunks.
```

> 4 source documents are chunked, embedded with `all-MiniLM-L6-v2`, and stored in ChromaDB.

---

### Step 2 — Factual question

```
$ python main.py ask --query "What is machine learning?"

2026-04-27 09:13:00 | INFO | studymind.agent    | Agent run started | query='What is machine learning?'
2026-04-27 09:13:00 | INFO | studymind.agent    | Question classified as: factual
2026-04-27 09:13:00 | INFO | studymind.retriever| Retrieved 5 chunks for query: 'What is machine learning?'
2026-04-27 09:13:00 | INFO | studymind.agent    | Retrieved 5 chunks
2026-04-27 09:13:00 | INFO | studymind.agent    | Generation attempt 1/3
2026-04-27 09:13:00 | INFO | studymind.generator| Calling Claude API | model=claude-3-haiku-20240307 | question_type=factual
2026-04-27 09:13:01 | INFO | studymind.agent    | Agent run complete | success=True | confidence=0.82 | attempts=1

============================================================
Answer  (confidence: 0.82)
============================================================
Machine learning is a subset of artificial intelligence in which systems learn
from data rather than being explicitly programmed with rules. Instead of a
programmer writing out every possible scenario, a machine learning model
discovers patterns in training examples and generalizes those patterns to make
predictions on new, unseen data. There are three main paradigms: supervised
learning, unsupervised learning, and reinforcement learning.

[Type: factual | Chunks used: 5 | Attempts: 1]
```

> The agent classifies the question as *factual*, retrieves 5 relevant chunks, and returns an answer with confidence **0.82** in a single attempt.

---

### Step 3 — Conceptual question

```
$ python main.py ask --query "How does gradient descent work?"

2026-04-27 09:14:10 | INFO | studymind.agent    | Agent run started | query='How does gradient descent work?'
2026-04-27 09:14:10 | INFO | studymind.agent    | Question classified as: conceptual
2026-04-27 09:14:11 | INFO | studymind.retriever| Retrieved 5 chunks for query: 'How does gradient descent work?'
2026-04-27 09:14:11 | INFO | studymind.agent    | Retrieved 5 chunks
2026-04-27 09:14:11 | INFO | studymind.agent    | Generation attempt 1/3
2026-04-27 09:14:11 | INFO | studymind.generator| Calling Claude API | model=claude-3-haiku-20240307 | question_type=conceptual
2026-04-27 09:14:12 | INFO | studymind.agent    | Agent run complete | success=True | confidence=0.79 | attempts=1

============================================================
Answer  (confidence: 0.79)
============================================================
Gradient descent is an optimization algorithm used to train machine learning
models. It works by computing the gradient of the loss function with respect
to the model's parameters, which tells us the direction of steepest increase
in the loss. By taking a step in the opposite direction (steepest descent),
the algorithm reduces the loss iteratively. The size of each step is
controlled by the learning rate — too large and the model overshoots the
minimum; too small and training becomes very slow.

[Type: conceptual | Chunks used: 5 | Attempts: 1]
```

> A different system prompt is selected for conceptual questions, producing an explanation-focused response rather than a definition.

---

### Step 4 — Input guardrail rejection

```
$ python main.py ask --query "12345"

2026-04-27 09:15:03 | WARNING | studymind.agent | Input rejected: Query must contain at least one letter.

[Query rejected] Query must contain at least one letter.
```

> The input guardrail fires immediately — no retrieval or Claude call is made. The same guard catches queries that are too short, too long, or contain prompt-injection patterns.

---

### Step 5 — Unit test suite (22/22 passing)

```
$ pytest tests/ -v

========================= test session starts ==========================
platform darwin -- Python 3.14.3, pytest-9.0.3

tests/test_guardrails.py::test_valid_input_passes                PASSED
tests/test_guardrails.py::test_too_short_input_rejected          PASSED
tests/test_guardrails.py::test_no_letters_rejected               PASSED
tests/test_guardrails.py::test_too_long_input_rejected           PASSED
tests/test_guardrails.py::test_jailbreak_phrase_rejected         PASSED
tests/test_guardrails.py::test_system_prompt_phrase_rejected     PASSED
tests/test_guardrails.py::test_normal_conceptual_question_passes PASSED
tests/test_guardrails.py::test_valid_output_passes               PASSED
tests/test_guardrails.py::test_empty_output_rejected             PASSED
tests/test_guardrails.py::test_whitespace_only_rejected          PASSED
tests/test_guardrails.py::test_refusal_phrase_rejected           PASSED
tests/test_guardrails.py::test_ai_refusal_phrase_rejected        PASSED
tests/test_guardrails.py::test_short_but_valid_output            PASSED
tests/test_guardrails.py::test_high_confidence_with_close_chunks PASSED
tests/test_guardrails.py::test_low_confidence_with_no_chunks     PASSED
tests/test_guardrails.py::test_low_confidence_with_distant_chunks PASSED
tests/test_guardrails.py::test_confidence_always_in_valid_range  PASSED
tests/test_guardrails.py::test_confidence_returns_float          PASSED
tests/test_retriever.py::test_retrieve_returns_correct_structure PASSED
tests/test_retriever.py::test_retrieve_calls_collection_with_correct_args PASSED
tests/test_retriever.py::test_retrieve_multiple_results          PASSED
tests/test_retriever.py::test_retrieve_embeds_query              PASSED

========================== 22 passed in 2.90s ==========================
```

> All 22 unit tests pass with no API key required. Tests cover input validation, output validation, confidence scoring, and retriever behavior.

---

## Base Project (Module 2 Origin)

This project evolved from my **Module 2: AI Debugging Assistant** — a simple single-turn script that sent an error message directly to Claude and printed a plain-text explanation. That prototype had no memory, no knowledge retrieval, no guardrails, and no way to measure whether its answers were correct.

StudyMind extends that foundation into a full applied AI system by adding:

| Module 2 Baseline | StudyMind Extension |
|---|---|
| Single Claude API call | Multi-step agentic loop with retry |
| No context beyond the user's message | RAG: ChromaDB + sentence-transformers |
| No validation | Input and output guardrails |
| No logging | Structured logging to file + console |
| No tests | Unit tests + automated evaluation harness |

---

## System Architecture

![StudyMind Architecture](assets/architecture.png)

### Component Overview

| Component | Role |
|---|---|
| **Input Guardrails** | Reject queries that are too short, contain no letters, exceed 2000 chars, or match a blocklist of prompt-injection patterns |
| **Agent Orchestrator** | Classifies the question (factual / conceptual / general), coordinates retrieval and generation, manages the retry loop |
| **Question Classifier** | Keyword heuristic that selects the most appropriate system prompt for Claude |
| **Retriever** | Embeds the query with `sentence-transformers` and queries ChromaDB for the top-K most similar chunks |
| **ChromaDB** | Persistent vector store holding embedded document chunks |
| **Context Builder** | Formats retrieved chunks with source citations into a structured prompt |
| **Generator** | Calls the Claude API with the context-augmented prompt |
| **Output Guardrails + Confidence** | Validates the response, scores confidence using retrieval distance + response length + keyword overlap |
| **Retry Loop** | If confidence < 0.7, re-calls the generator (up to `MAX_RETRIES` times) |
| **Logger** | Writes every step to `studymind.log` and the console |

---

## Setup Instructions

### 1. Clone and enter the repo

```bash
git clone https://github.com/yourusername/applied-ai-system-project.git
cd applied-ai-system-project
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> Note: `sentence-transformers` will download the `all-MiniLM-L6-v2` model (~90 MB) on first use and cache it locally.

### 4. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and set your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-...
```

All other defaults work out of the box. See the [Configuration](#configuration) table below.

### 5. (Optional) Regenerate the architecture diagram

```bash
python generate_diagram.py
```

### 6. Ingest study documents

```bash
python main.py ingest --data-dir ./data/sample_docs
```

This chunks and embeds all `.txt` files in the directory, storing vectors in `./chroma_store`. Use `--force` to re-ingest if you change the documents.

### 7. Ask a question

```bash
python main.py ask --query "What is machine learning?"
```

---

## Sample Interactions

### Example 1 — Factual question

```
$ python main.py ask --query "What is machine learning?"

============================================================
Answer  (confidence: 0.82)
============================================================
Machine learning is a subset of artificial intelligence in which systems learn from
data rather than being explicitly programmed with rules. Instead of a programmer
writing out every possible scenario, a machine learning model discovers patterns
in training examples and generalizes those patterns to make predictions on new,
unseen data. There are three main paradigms: supervised learning, unsupervised
learning, and reinforcement learning.

[Type: factual | Chunks used: 5 | Attempts: 1]
```

### Example 2 — Conceptual question

```
$ python main.py ask --query "How does gradient descent work?"

============================================================
Answer  (confidence: 0.79)
============================================================
Gradient descent is an optimization algorithm used to train machine learning models.
It works by computing the gradient of the loss function with respect to the model's
parameters, which tells us the direction of steepest increase in the loss. By taking
a step in the opposite direction (steepest descent), the algorithm reduces the loss
iteratively. The size of each step is controlled by the learning rate — too large and
the model overshoots the minimum; too small and training becomes very slow.

[Type: conceptual | Chunks used: 5 | Attempts: 1]
```

### Example 3 — Guardrail rejection

```
$ python main.py ask --query "12345"

[Query rejected] Query must contain at least one letter.
```

### Example 4 — Low-confidence retry

When the first response scores below the 0.7 threshold, the agent automatically retries and logs each attempt. The final answer and attempt count are shown in the output footer.

---

## Running Tests

### Unit tests

```bash
pytest tests/ -v
```

Unit tests for the retriever and guardrails modules run entirely with mocks — no API key or ChromaDB required.

### Evaluation harness

```bash
python tests/evaluate.py
```

Requires a configured `.env` and an ingested knowledge base. Runs 6 predefined question-answer test cases and prints a summary:

```
======================================================================
  Evaluation Summary
======================================================================
  Total tests:      6
  Passed:           5  (83%)
  Failed:           1
  Avg confidence:   0.774
======================================================================
```

---

## Design Decisions

**Why ChromaDB?**
ChromaDB offers persistent local storage with no server required, making it straightforward for others to reproduce the setup. It uses L2 distance for similarity search, which works well with `all-MiniLM-L6-v2` embeddings.

**Why heuristic confidence scoring?**
Calling a second LLM to judge every response would double latency and cost. The three-factor heuristic (retrieval distance + response length + keyword overlap) provides a useful signal at zero extra cost. Its known weakness is that it rewards verbosity — a limitation documented in `model_card.md`.

**Why a retry loop instead of just higher temperature?**
The retry loop is transparent and logged. If the system has to retry, the log entry explains why. Adjusting temperature or top-p silently would make debugging much harder.

**Trade-off: chunk size**
500-word chunks with 50-word overlap balance context richness against ChromaDB query overhead. Larger chunks reduce context fragmentation but increase the prompt size passed to Claude, which raises cost.

---

## Testing Summary

- 11 unit tests covering input validation, output validation, and confidence scoring edge cases
- 6 end-to-end evaluation test cases run against the live agent
- In testing: 5 of 6 evaluation cases passed consistently; the lowest-confidence case involved gradient descent, where the retrieved chunks were slightly less on-topic than for other questions
- Average confidence across passing cases: ~0.77
- The heuristic confidence score correctly flagged two initially low-quality responses during retry testing, both of which improved on the second attempt

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | *(required)* | Your Anthropic API key |
| `CLAUDE_MODEL` | `claude-3-haiku-20240307` | Claude model to use for generation |
| `CHROMA_PERSIST_DIR` | `./chroma_store` | Where ChromaDB stores its data |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence-transformers model for embeddings |
| `MAX_RETRIES` | `2` | Max retry attempts if confidence is below threshold |
| `CONFIDENCE_THRESHOLD` | `0.7` | Minimum confidence score to accept a response |
| `TOP_K_RESULTS` | `5` | Number of chunks to retrieve per query |
| `LOG_LEVEL` | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `LOG_FILE` | `studymind.log` | Log file path |

---

## Project Structure

```
.
├── assets/
│   └── architecture.png       # System architecture diagram
├── data/
│   └── sample_docs/           # Knowledge base source documents
│       ├── ai_fundamentals.txt
│       ├── nlp_basics.txt
│       ├── rag_systems.txt
│       └── study_techniques.txt
├── src/
│   ├── __init__.py
│   ├── agent.py               # Agentic orchestrator + retry loop
│   ├── generator.py           # Claude API integration
│   ├── guardrails.py          # Input/output validation + confidence scoring
│   ├── ingestion.py           # Document chunking + ChromaDB ingestion
│   ├── logger.py              # Shared logger setup
│   └── retriever.py           # Embedding-based similarity retrieval
├── tests/
│   ├── __init__.py
│   ├── evaluate.py            # End-to-end evaluation harness
│   ├── test_guardrails.py     # Unit tests: guardrails
│   └── test_retriever.py      # Unit tests: retriever (mocked)
├── .env.example               # Environment variable template
├── generate_diagram.py        # Generates assets/architecture.png
├── main.py                    # CLI entry point
├── model_card.md              # Model card and ethics reflection
└── requirements.txt
```

---

## Known Limitations

- Confidence scoring is heuristic and can reward long responses that happen to share words with source chunks, regardless of factual accuracy
- The system has no persistent conversation history — each query is independent
- `all-MiniLM-L6-v2` is a small, efficient model; a larger embedding model would improve retrieval quality at the cost of speed
- Only `.txt` files are supported for ingestion; PDF and Markdown support would require additional parsing libraries
- No real-time information; answers are bounded by what is in the knowledge base

---

## Reflection

See [model_card.md](model_card.md) for the full reflection on limitations, biases, potential misuse, and collaboration with AI during this project.

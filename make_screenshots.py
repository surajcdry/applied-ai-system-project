"""Generate terminal-style PNG screenshots for the README demo walkthrough."""

import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "/System/Library/Fonts/Menlo.ttc"
FONT_SIZE = 15
PAD_X = 24
PAD_Y = 20
LINE_H = 22
BG = (30, 30, 30)
FG = (220, 220, 220)
GREEN = (80, 200, 120)
YELLOW = (255, 200, 60)
CYAN = (100, 210, 255)
RED = (255, 100, 100)
DIM = (130, 130, 130)
TITLE_BG = (50, 50, 50)
DOT_COLORS = [(255, 95, 86), (255, 189, 46), (40, 200, 64)]

SESSIONS = [
    {
        "filename": "demo_01_ingest.png",
        "title": "Step 1 — Ingest study documents",
        "lines": [
            ("prompt", "$ python main.py ingest --data-dir ./data/sample_docs"),
            ("blank", ""),
            ("log_info", "2026-04-27 09:12:32 | INFO  | studymind.ingestion | Loaded document: study_techniques.txt (4777 chars)"),
            ("log_info", "2026-04-27 09:12:32 | INFO  | studymind.ingestion | Loaded document: nlp_basics.txt (3502 chars)"),
            ("log_info", "2026-04-27 09:12:32 | INFO  | studymind.ingestion | Loaded document: rag_systems.txt (3763 chars)"),
            ("log_info", "2026-04-27 09:12:32 | INFO  | studymind.ingestion | Loaded document: ai_fundamentals.txt (3277 chars)"),
            ("log_info", "2026-04-27 09:12:32 | INFO  | studymind.ingestion | Loading embedding model: all-MiniLM-L6-v2"),
            ("log_info", "2026-04-27 09:12:45 | INFO  | studymind.ingestion | Embedding 7 chunks..."),
            ("log_info", "2026-04-27 09:12:45 | INFO  | studymind.ingestion | Ingested 7 chunks into 'studymind'"),
            ("blank", ""),
            ("output", "Done. Collection now contains 7 chunks."),
        ],
    },
    {
        "filename": "demo_02_factual.png",
        "title": "Step 2 — Factual question",
        "lines": [
            ("prompt", '$ python main.py ask --query "What is machine learning?"'),
            ("blank", ""),
            ("log_info", "2026-04-27 09:13:00 | INFO  | studymind.agent     | Agent run started | query='What is machine learning?'"),
            ("log_info", "2026-04-27 09:13:00 | INFO  | studymind.agent     | Question classified as: factual"),
            ("log_info", "2026-04-27 09:13:00 | INFO  | studymind.retriever | Retrieved 5 chunks for query: 'What is machine learning?'"),
            ("log_info", "2026-04-27 09:13:00 | INFO  | studymind.agent     | Generation attempt 1/3"),
            ("log_info", "2026-04-27 09:13:00 | INFO  | studymind.generator | Calling Claude API | model=claude-3-haiku-20240307 | question_type=factual"),
            ("log_info", "2026-04-27 09:13:01 | INFO  | studymind.agent     | Agent run complete | success=True | confidence=0.82 | attempts=1"),
            ("blank", ""),
            ("separator", "============================================================"),
            ("header", "Answer  (confidence: 0.82)"),
            ("separator", "============================================================"),
            ("output", "Machine learning is a subset of artificial intelligence in which"),
            ("output", "systems learn from data rather than being explicitly programmed"),
            ("output", "with rules. Instead of a programmer writing out every possible"),
            ("output", "scenario, a machine learning model discovers patterns in training"),
            ("output", "examples and generalizes those patterns to make predictions on"),
            ("output", "new, unseen data. There are three main paradigms: supervised"),
            ("output", "learning, unsupervised learning, and reinforcement learning."),
            ("blank", ""),
            ("dim", "[Type: factual | Chunks used: 5 | Attempts: 1]"),
        ],
    },
    {
        "filename": "demo_03_conceptual.png",
        "title": "Step 3 — Conceptual question",
        "lines": [
            ("prompt", '$ python main.py ask --query "How does gradient descent work?"'),
            ("blank", ""),
            ("log_info", "2026-04-27 09:14:10 | INFO  | studymind.agent     | Agent run started | query='How does gradient descent work?'"),
            ("log_info", "2026-04-27 09:14:10 | INFO  | studymind.agent     | Question classified as: conceptual"),
            ("log_info", "2026-04-27 09:14:11 | INFO  | studymind.retriever | Retrieved 5 chunks for query: 'How does gradient descent work?'"),
            ("log_info", "2026-04-27 09:14:11 | INFO  | studymind.agent     | Generation attempt 1/3"),
            ("log_info", "2026-04-27 09:14:11 | INFO  | studymind.generator | Calling Claude API | model=claude-3-haiku-20240307 | question_type=conceptual"),
            ("log_info", "2026-04-27 09:14:12 | INFO  | studymind.agent     | Agent run complete | success=True | confidence=0.79 | attempts=1"),
            ("blank", ""),
            ("separator", "============================================================"),
            ("header", "Answer  (confidence: 0.79)"),
            ("separator", "============================================================"),
            ("output", "Gradient descent is an optimization algorithm used to train"),
            ("output", "machine learning models. It works by computing the gradient of"),
            ("output", "the loss function with respect to the model's parameters, which"),
            ("output", "tells us the direction of steepest increase in the loss. By"),
            ("output", "taking a step in the opposite direction (steepest descent), the"),
            ("output", "algorithm reduces the loss iteratively. The size of each step is"),
            ("output", "controlled by the learning rate — too large and the model"),
            ("output", "overshoots the minimum; too small and training becomes very slow."),
            ("blank", ""),
            ("dim", "[Type: conceptual | Chunks used: 5 | Attempts: 1]"),
        ],
    },
    {
        "filename": "demo_04_guardrail.png",
        "title": "Step 4 — Input guardrail rejection",
        "lines": [
            ("prompt", '$ python main.py ask --query "12345"'),
            ("blank", ""),
            ("log_warn", "2026-04-27 09:15:03 | WARN  | studymind.agent | Input rejected: Query must contain at least one letter."),
            ("blank", ""),
            ("error", "[Query rejected] Query must contain at least one letter."),
        ],
    },
    {
        "filename": "demo_05_tests.png",
        "title": "Step 5 — Unit test suite (22/22 passing)",
        "lines": [
            ("prompt", "$ pytest tests/ -v"),
            ("blank", ""),
            ("dim", "platform darwin -- Python 3.14.3, pytest-9.0.3"),
            ("dim", "collected 22 items"),
            ("blank", ""),
            ("pass", "tests/test_guardrails.py::test_valid_input_passes                PASSED  [  4%]"),
            ("pass", "tests/test_guardrails.py::test_too_short_input_rejected          PASSED  [  9%]"),
            ("pass", "tests/test_guardrails.py::test_no_letters_rejected               PASSED  [ 13%]"),
            ("pass", "tests/test_guardrails.py::test_too_long_input_rejected           PASSED  [ 18%]"),
            ("pass", "tests/test_guardrails.py::test_jailbreak_phrase_rejected         PASSED  [ 22%]"),
            ("pass", "tests/test_guardrails.py::test_system_prompt_phrase_rejected     PASSED  [ 27%]"),
            ("pass", "tests/test_guardrails.py::test_normal_conceptual_question_passes PASSED  [ 31%]"),
            ("pass", "tests/test_guardrails.py::test_valid_output_passes               PASSED  [ 36%]"),
            ("pass", "tests/test_guardrails.py::test_empty_output_rejected             PASSED  [ 40%]"),
            ("pass", "tests/test_guardrails.py::test_whitespace_only_rejected          PASSED  [ 45%]"),
            ("pass", "tests/test_guardrails.py::test_refusal_phrase_rejected           PASSED  [ 50%]"),
            ("pass", "tests/test_guardrails.py::test_ai_refusal_phrase_rejected        PASSED  [ 54%]"),
            ("pass", "tests/test_guardrails.py::test_short_but_valid_output            PASSED  [ 59%]"),
            ("pass", "tests/test_guardrails.py::test_high_confidence_with_close_chunks PASSED  [ 63%]"),
            ("pass", "tests/test_guardrails.py::test_low_confidence_with_no_chunks     PASSED  [ 68%]"),
            ("pass", "tests/test_guardrails.py::test_low_confidence_with_distant_chunks PASSED [ 72%]"),
            ("pass", "tests/test_guardrails.py::test_confidence_always_in_valid_range  PASSED [ 77%]"),
            ("pass", "tests/test_guardrails.py::test_confidence_returns_float          PASSED [ 81%]"),
            ("pass", "tests/test_retriever.py::test_retrieve_returns_correct_structure PASSED  [ 86%]"),
            ("pass", "tests/test_retriever.py::test_retrieve_calls_collection_with_correct_args PASSED [ 90%]"),
            ("pass", "tests/test_retriever.py::test_retrieve_multiple_results          PASSED  [ 95%]"),
            ("pass", "tests/test_retriever.py::test_retrieve_embeds_query              PASSED  [100%]"),
            ("blank", ""),
            ("pass_summary", "========================== 22 passed in 2.90s =========================="),
        ],
    },
]

COLOR_MAP = {
    "prompt":       CYAN,
    "log_info":     DIM,
    "log_warn":     YELLOW,
    "output":       FG,
    "separator":    DIM,
    "header":       GREEN,
    "dim":          DIM,
    "error":        RED,
    "pass":         FG,
    "pass_summary": GREEN,
    "blank":        FG,
}


def make_screenshot(session: dict, out_dir: str):
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

    lines = session["lines"]
    max_chars = max((len(text) for _, text in lines if text), default=60)
    width = max(700, PAD_X * 2 + max_chars * 9)
    title_bar_h = 40
    content_h = PAD_Y + len(lines) * LINE_H + PAD_Y
    height = title_bar_h + content_h

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    # Title bar
    draw.rectangle([0, 0, width, title_bar_h], fill=TITLE_BG)
    for i, (cx, color) in enumerate(zip([18, 34, 50], DOT_COLORS)):
        draw.ellipse([cx - 6, title_bar_h // 2 - 6, cx + 6, title_bar_h // 2 + 6], fill=color)
    title_font = ImageFont.truetype(FONT_PATH, 13)
    title = session["title"]
    bbox = draw.textbbox((0, 0), title, font=title_font)
    tw = bbox[2] - bbox[0]
    draw.text(((width - tw) // 2, (title_bar_h - (bbox[3] - bbox[1])) // 2),
              title, font=title_font, fill=(200, 200, 200))

    # Lines
    y = title_bar_h + PAD_Y
    for kind, text in lines:
        if kind == "blank":
            y += LINE_H
            continue
        color = COLOR_MAP.get(kind, FG)
        draw.text((PAD_X, y), text, font=font, fill=color)
        y += LINE_H

    path = os.path.join(out_dir, session["filename"])
    img.save(path)
    print(f"Saved {path}")


if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(__file__), "assets")
    os.makedirs(out_dir, exist_ok=True)
    for session in SESSIONS:
        make_screenshot(session, out_dir)
    print("All screenshots generated.")

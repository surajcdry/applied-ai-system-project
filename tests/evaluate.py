#!/usr/bin/env python3
"""
StudyMind Evaluation Harness

Runs predefined question-answer test cases against the live agent and prints a
formatted summary of pass/fail results, confidence scores, and keyword matches.

Usage:
  python tests/evaluate.py

Requires:
  - .env with ANTHROPIC_API_KEY set
  - Knowledge base already ingested (run: python main.py ingest)
"""

import os
import sys
from pathlib import Path

# Allow running from repo root
sys.path.insert(0, str(Path(__file__).parent.parent))

import chromadb
from dotenv import load_dotenv

load_dotenv()

from src.agent import StudyMindAgent
from src.generator import Generator
from src.retriever import Retriever

TEST_CASES = [
    {
        "id": 1,
        "query": "What is machine learning?",
        "expected_keywords": ["data", "learn", "algorithm", "model", "pattern"],
        "min_confidence": 0.6,
    },
    {
        "id": 2,
        "query": "Explain how transformers use attention mechanisms",
        "expected_keywords": ["attention", "transformer", "sequence", "weight", "token"],
        "min_confidence": 0.6,
    },
    {
        "id": 3,
        "query": "What is RAG and why is it useful?",
        "expected_keywords": ["retrieval", "context", "hallucination", "vector", "generation"],
        "min_confidence": 0.6,
    },
    {
        "id": 4,
        "query": "Describe the spaced repetition study technique",
        "expected_keywords": ["repetition", "memory", "interval", "recall", "review"],
        "min_confidence": 0.6,
    },
    {
        "id": 5,
        "query": "How does gradient descent work?",
        "expected_keywords": ["gradient", "loss", "minimize", "learning rate", "parameter"],
        "min_confidence": 0.6,
    },
    {
        "id": 6,
        "query": "What is overfitting and how can it be prevented?",
        "expected_keywords": ["overfitting", "generalize", "regularization", "dropout", "training"],
        "min_confidence": 0.6,
    },
]


def _find_matching_keyword(response: str, keywords: list) -> str | None:
    response_lower = response.lower()
    for kw in keywords:
        if kw.lower() in response_lower:
            return kw
    return None


def run_evaluation(agent: StudyMindAgent) -> dict:
    results = []

    print("\n" + "=" * 70)
    print("  StudyMind Evaluation Harness")
    print("=" * 70)
    print(f"  Running {len(TEST_CASES)} test cases...\n")

    for tc in TEST_CASES:
        print(f"  [{tc['id']}/{len(TEST_CASES)}] {tc['query'][:60]}{'...' if len(tc['query']) > 60 else ''}")

        result = agent.run(tc["query"])

        if not result["success"]:
            record = {
                "id": tc["id"],
                "query": tc["query"],
                "passed": False,
                "reason": f"Agent failed: {result['reason']}",
                "confidence": 0.0,
                "matched_keyword": None,
                "attempts": result["attempts"],
            }
            print(f"       FAIL - Agent error: {result['reason']}")
            results.append(record)
            continue

        confidence = result["confidence"]
        matched_kw = _find_matching_keyword(result["response"], tc["expected_keywords"])

        confidence_ok = confidence >= tc["min_confidence"]
        keyword_ok = matched_kw is not None

        passed = confidence_ok and keyword_ok
        fail_reasons = []
        if not confidence_ok:
            fail_reasons.append(f"confidence {confidence:.2f} < {tc['min_confidence']}")
        if not keyword_ok:
            fail_reasons.append(f"no keyword found from {tc['expected_keywords']}")

        status = "PASS" if passed else "FAIL"
        kw_display = f"'{matched_kw}'" if matched_kw else "none"
        print(
            f"       {status} | confidence={confidence:.2f} | "
            f"keyword={kw_display} | attempts={result['attempts']}"
        )
        if fail_reasons:
            print(f"              Reasons: {'; '.join(fail_reasons)}")

        results.append(
            {
                "id": tc["id"],
                "query": tc["query"],
                "passed": passed,
                "reason": "; ".join(fail_reasons) if fail_reasons else "",
                "confidence": confidence,
                "matched_keyword": matched_kw,
                "attempts": result["attempts"],
            }
        )

    # Summary
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    failed = total - passed
    avg_confidence = sum(r["confidence"] for r in results) / total if total else 0.0
    pass_rate = passed / total if total else 0.0

    print("\n" + "=" * 70)
    print("  Evaluation Summary")
    print("=" * 70)
    print(f"  Total tests:      {total}")
    print(f"  Passed:           {passed}  ({pass_rate:.0%})")
    print(f"  Failed:           {failed}")
    print(f"  Avg confidence:   {avg_confidence:.3f}")
    print("=" * 70 + "\n")

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": pass_rate,
        "avg_confidence": avg_confidence,
        "results": results,
    }


def _build_agent() -> StudyMindAgent:
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_store")
    client = chromadb.PersistentClient(path=persist_dir)
    existing = [c.name for c in client.list_collections()]
    if "studymind" not in existing:
        print(
            "[Error] No 'studymind' collection found. Run 'python main.py ingest' first.",
            file=sys.stderr,
        )
        sys.exit(1)
    collection = client.get_collection("studymind")
    retriever = Retriever(collection)
    generator = Generator()
    return StudyMindAgent(retriever, generator)


if __name__ == "__main__":
    agent = _build_agent()
    summary = run_evaluation(agent)
    sys.exit(0 if summary["failed"] == 0 else 1)

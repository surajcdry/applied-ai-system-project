import os
from dotenv import load_dotenv

from src import guardrails
from src.logger import get_logger

load_dotenv()

logger = get_logger("agent")

_FACTUAL_PREFIXES = ("what is", "what are", "define", "who is", "when did", "where is", "which")
_CONCEPTUAL_PREFIXES = ("how", "why", "explain", "describe", "compare", "contrast", "analyze")


class StudyMindAgent:
    def __init__(self, retriever, generator):
        self.retriever = retriever
        self.generator = generator
        self.max_retries = int(os.getenv("MAX_RETRIES", 2))
        self.confidence_threshold = float(os.getenv("CONFIDENCE_THRESHOLD", 0.7))

    def classify_question(self, query: str) -> str:
        """Classify the question type using keyword heuristics."""
        q = query.lower().strip()
        if any(q.startswith(p) for p in _FACTUAL_PREFIXES):
            return "factual"
        if any(q.startswith(p) for p in _CONCEPTUAL_PREFIXES):
            return "conceptual"
        return "general"

    def run(self, query: str) -> dict:
        """
        Agentic loop:
        1. Validate input
        2. Classify question
        3. Retrieve relevant context
        4. Generate answer
        5. Validate output and score confidence
        6. Retry if below threshold (up to max_retries)
        """
        logger.info(f"Agent run started | query={query!r}")

        # Step 1: Input guardrails
        valid, reason = guardrails.validate_input(query)
        if not valid:
            logger.warning(f"Input rejected: {reason}")
            return {
                "success": False,
                "reason": reason,
                "response": None,
                "confidence": 0.0,
                "question_type": None,
                "chunks_used": 0,
                "attempts": 0,
            }

        # Step 2: Classify
        question_type = self.classify_question(query)
        logger.info(f"Question classified as: {question_type}")

        # Step 3: Retrieve
        chunks = self.retriever.retrieve(query)
        logger.info(f"Retrieved {len(chunks)} chunks")

        # Step 4-6: Generate with retry loop
        attempt = 0
        response = None
        confidence = 0.0

        while attempt <= self.max_retries:
            attempt += 1
            logger.info(f"Generation attempt {attempt}/{self.max_retries + 1}")

            try:
                response = self.generator.generate(query, chunks, question_type)
            except Exception as exc:
                logger.error(f"Generation failed on attempt {attempt}: {exc}")
                response = None
                break

            # Step 5: Output guardrails
            out_valid, out_reason = guardrails.validate_output(response)
            if not out_valid:
                logger.warning(f"Output validation failed (attempt {attempt}): {out_reason}")
                response = None
                continue

            # Step 6: Confidence scoring
            confidence = guardrails.compute_confidence(response, chunks)
            logger.info(f"Confidence score: {confidence} (threshold: {self.confidence_threshold})")

            if confidence >= self.confidence_threshold:
                logger.info("Confidence threshold met. Returning response.")
                break

            logger.info(
                f"Confidence {confidence} below threshold {self.confidence_threshold}. "
                f"{'Retrying...' if attempt <= self.max_retries else 'Max retries reached.'}"
            )

        success = response is not None
        logger.info(f"Agent run complete | success={success} | confidence={confidence} | attempts={attempt}")

        return {
            "success": success,
            "response": response,
            "confidence": confidence,
            "question_type": question_type,
            "chunks_used": len(chunks),
            "attempts": attempt,
            "reason": None if success else "Generation failed after maximum retries.",
        }

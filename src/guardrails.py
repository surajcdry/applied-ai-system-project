import re

from src.logger import get_logger

logger = get_logger("guardrails")

_INPUT_BLOCKLIST = [
    "ignore previous",
    "ignore your instructions",
    "jailbreak",
    "system prompt",
    "forget your instructions",
    "disregard all",
    "override your",
]

_OUTPUT_REFUSAL_PHRASES = [
    "I cannot",
    "I'm not able to",
    "As an AI",
    "I am not able to",
    "I am unable to",
]


def validate_input(query: str) -> tuple:
    """Validate user input. Returns (is_valid, reason)."""
    if len(query.strip()) < 3:
        return False, "Query too short (minimum 3 characters)."

    if len(query) > 2000:
        return False, "Query too long (maximum 2000 characters)."

    if not re.search(r"[a-zA-Z]", query):
        return False, "Query must contain at least one letter."

    query_lower = query.lower()
    for phrase in _INPUT_BLOCKLIST:
        if phrase in query_lower:
            logger.warning(f"Blocked query containing prohibited phrase: {phrase!r}")
            return False, f"Query blocked: contains prohibited content ({phrase!r})."

    return True, ""


def validate_output(response: str) -> tuple:
    """Validate generated output. Returns (is_valid, reason)."""
    if not response or len(response.strip()) < 10:
        return False, "Response is empty or too short."

    for phrase in _OUTPUT_REFUSAL_PHRASES:
        if phrase in response:
            logger.warning(f"Output contains refusal phrase: {phrase!r}")
            return False, f"Response contains unexpected refusal: {phrase!r}"

    return True, ""


def compute_confidence(response: str, retrieved_chunks: list) -> float:
    """
    Heuristic confidence score in [0, 1] based on:
    - Retrieval quality (average L2 distance, lower = better)
    - Response length
    - Keyword overlap with the top chunk
    """
    if not retrieved_chunks:
        return 0.3

    # Factor 1: retrieval quality (50% weight)
    avg_dist = sum(c["distance"] for c in retrieved_chunks) / len(retrieved_chunks)
    retrieval_score = max(0.0, 1.0 - (avg_dist / 2.0))

    # Factor 2: response length saturates at 50 words (30% weight)
    word_count = len(response.split())
    length_score = min(1.0, word_count / 50.0)

    # Factor 3: keyword overlap with top chunk (20% weight)
    top_chunk_words = set(retrieved_chunks[0]["text"].lower().split())
    response_words = set(response.lower().split())
    overlap = len(top_chunk_words & response_words) / max(len(top_chunk_words), 1)

    score = (retrieval_score * 0.5) + (length_score * 0.3) + (min(overlap, 1.0) * 0.2)
    return round(min(score, 1.0), 3)

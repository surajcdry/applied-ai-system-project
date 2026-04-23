import os
import anthropic
from dotenv import load_dotenv

from src.logger import get_logger

load_dotenv()

logger = get_logger("generator")

_SYSTEM_PROMPTS = {
    "factual": (
        "You are StudyMind, a precise AI study assistant. "
        "Answer questions only using the provided context. "
        "Be concise and accurate. If the context does not contain enough information to answer, "
        "say so clearly rather than guessing."
    ),
    "conceptual": (
        "You are StudyMind, an AI study assistant that excels at explaining concepts. "
        "Use the provided context as your primary source and explain ideas clearly with examples. "
        "You may synthesize related ideas from the context but do not introduce information "
        "that contradicts or is entirely absent from the context."
    ),
    "general": (
        "You are StudyMind, an AI-powered study assistant. "
        "Use the provided context from study materials to answer the student's question accurately. "
        "Prioritize clarity and completeness. Cite which part of the context supports your answer when helpful."
    ),
}


class Generator:
    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-haiku-20240307")
        logger.info(f"Generator initialized with model: {self.model}")

    def generate(self, query: str, context_chunks: list, question_type: str = "general") -> str:
        """Generate a response using the Claude API with retrieved context."""
        system_prompt = _SYSTEM_PROMPTS.get(question_type, _SYSTEM_PROMPTS["general"])

        context_text = "\n---\n".join(
            f"[Source: {c['source']}]\n{c['text']}" for c in context_chunks
        )

        user_message = (
            f"Context from study materials:\n{context_text}\n\n"
            f"Student question: {query}\n\n"
            "Please provide a clear, accurate answer based on the context above."
        )

        logger.info(f"Calling Claude API | model={self.model} | question_type={question_type}")

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )

        answer = response.content[0].text
        logger.info(
            f"Claude response received | "
            f"input_tokens={response.usage.input_tokens} | "
            f"output_tokens={response.usage.output_tokens}"
        )
        return answer

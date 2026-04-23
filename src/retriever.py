import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from src.logger import get_logger

load_dotenv()

logger = get_logger("retriever")


class Retriever:
    def __init__(self, collection, embedding_model_name: str = None):
        model_name = embedding_model_name or os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        self.collection = collection
        self.model = SentenceTransformer(model_name)
        logger.info(f"Retriever initialized with model: {model_name}")

    def retrieve(self, query: str, top_k: int = None) -> list:
        """Embed query and return top-k most relevant chunks."""
        top_k = top_k or int(os.getenv("TOP_K_RESULTS", 5))

        embedding = self.model.encode([query])[0]
        results = self.collection.query(
            query_embeddings=[embedding.tolist()],
            n_results=top_k,
        )

        docs = results["documents"][0]
        metas = results["metadatas"][0]
        dists = results["distances"][0]

        chunks = [
            {
                "text": d,
                "source": m["source"],
                "chunk": m["chunk"],
                "distance": dist,
            }
            for d, m, dist in zip(docs, metas, dists)
        ]

        logger.info(f"Retrieved {len(chunks)} chunks for query: {query!r}")
        return chunks

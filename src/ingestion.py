import os
from pathlib import Path

import chromadb
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from src.logger import get_logger

load_dotenv()

logger = get_logger("ingestion")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """Sliding-window word chunker."""
    words = text.split()
    if len(words) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += chunk_size - overlap

    return chunks


def load_documents(directory: str) -> list:
    """Read all .txt files from directory."""
    docs = []
    for path in Path(directory).glob("*.txt"):
        content = path.read_text(encoding="utf-8").strip()
        if content:
            docs.append({"filename": path.name, "content": content})
            logger.info(f"Loaded document: {path.name} ({len(content)} chars)")
    return docs


def ingest_documents(directory: str, collection_name: str = "studymind", force: bool = False):
    """Chunk, embed, and store documents in ChromaDB."""
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_store")
    embedding_model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

    client = chromadb.PersistentClient(path=persist_dir)

    if force:
        try:
            client.delete_collection(collection_name)
            logger.info(f"Deleted existing collection '{collection_name}' (force=True)")
        except Exception:
            pass

    existing = [c.name for c in client.list_collections()]
    if collection_name in existing and not force:
        collection = client.get_collection(collection_name)
        count = collection.count()
        if count > 0:
            logger.warning(
                f"Collection '{collection_name}' already has {count} documents. "
                "Use --force to re-ingest."
            )
            return collection

    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "l2"},
    )

    docs = load_documents(directory)
    if not docs:
        raise ValueError(f"No .txt files found in {directory}")

    logger.info(f"Loading embedding model: {embedding_model_name}")
    model = SentenceTransformer(embedding_model_name)

    all_chunks = []
    all_ids = []
    all_metadatas = []

    for doc in docs:
        chunks = chunk_text(doc["content"])
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc['filename']}_chunk_{i}"
            all_chunks.append(chunk)
            all_ids.append(chunk_id)
            all_metadatas.append({"source": doc["filename"], "chunk": i})

    logger.info(f"Embedding {len(all_chunks)} chunks...")
    embeddings = model.encode(all_chunks, show_progress_bar=True)

    collection.add(
        documents=all_chunks,
        embeddings=embeddings.tolist(),
        ids=all_ids,
        metadatas=all_metadatas,
    )

    logger.info(f"Ingested {len(all_chunks)} chunks into '{collection_name}'")
    return collection

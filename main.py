#!/usr/bin/env python3
"""
StudyMind CLI entry point.

Usage:
  python main.py ingest [--data-dir ./data/sample_docs] [--force]
  python main.py ask --query "What is machine learning?"
"""

import argparse
import os
import sys

import chromadb
from dotenv import load_dotenv

load_dotenv()


def get_collection(collection_name: str = "studymind"):
    """Load an existing ChromaDB collection. Raises if it hasn't been ingested yet."""
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_store")
    client = chromadb.PersistentClient(path=persist_dir)
    existing = [c.name for c in client.list_collections()]
    if collection_name not in existing:
        print(
            f"\n[Error] No collection '{collection_name}' found.\n"
            "Run 'python main.py ingest' first to build the knowledge base.",
            file=sys.stderr,
        )
        sys.exit(1)
    return client.get_collection(collection_name)


def cmd_ingest(args):
    from src.ingestion import ingest_documents

    print(f"Ingesting documents from: {args.data_dir}")
    collection = ingest_documents(args.data_dir, force=args.force)
    print(f"Done. Collection now contains {collection.count()} chunks.")


def cmd_ask(args):
    from src.agent import StudyMindAgent
    from src.generator import Generator
    from src.retriever import Retriever

    collection = get_collection()
    retriever = Retriever(collection)
    generator = Generator()
    agent = StudyMindAgent(retriever, generator)

    result = agent.run(args.query)

    if result["success"]:
        print(f"\n{'=' * 60}")
        print(f"Answer  (confidence: {result['confidence']:.2f})")
        print(f"{'=' * 60}")
        print(result["response"])
        print(f"\n[Type: {result['question_type']} | Chunks used: {result['chunks_used']} | Attempts: {result['attempts']}]")
    else:
        print(f"\n[Query rejected] {result['reason']}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="StudyMind: AI-powered study assistant with RAG.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # ingest subcommand
    ingest_parser = subparsers.add_parser("ingest", help="Load documents into the knowledge base.")
    ingest_parser.add_argument(
        "--data-dir",
        default="./data/sample_docs",
        help="Directory containing .txt files to ingest (default: ./data/sample_docs)",
    )
    ingest_parser.add_argument(
        "--force",
        action="store_true",
        help="Delete and re-create the collection even if it already exists.",
    )

    # ask subcommand
    ask_parser = subparsers.add_parser("ask", help="Ask a question using the knowledge base.")
    ask_parser.add_argument("--query", required=True, help="The question to ask.")

    args = parser.parse_args()

    if args.command == "ingest":
        cmd_ingest(args)
    elif args.command == "ask":
        cmd_ask(args)


if __name__ == "__main__":
    main()

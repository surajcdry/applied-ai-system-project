"""Unit tests for the Retriever module."""

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from src.retriever import Retriever


def _make_mock_collection(docs, metas, dists):
    col = MagicMock()
    col.query.return_value = {
        "documents": [docs],
        "metadatas": [metas],
        "distances": [dists],
    }
    return col


@patch("src.retriever.SentenceTransformer")
def test_retrieve_returns_correct_structure(MockST):
    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([[0.1] * 384])
    MockST.return_value = mock_model

    col = _make_mock_collection(
        ["Transformers use attention mechanisms."],
        [{"source": "nlp_basics.txt", "chunk": 0}],
        [0.3],
    )

    r = Retriever(col, "all-MiniLM-L6-v2")
    results = r.retrieve("What is attention?", top_k=1)

    assert len(results) == 1
    assert results[0]["text"] == "Transformers use attention mechanisms."
    assert results[0]["source"] == "nlp_basics.txt"
    assert results[0]["chunk"] == 0
    assert results[0]["distance"] == pytest.approx(0.3)


@patch("src.retriever.SentenceTransformer")
def test_retrieve_calls_collection_with_correct_args(MockST):
    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([[0.2] * 384])
    MockST.return_value = mock_model

    col = _make_mock_collection(["text"], [{"source": "f.txt", "chunk": 0}], [0.5])

    r = Retriever(col, "all-MiniLM-L6-v2")
    r.retrieve("test query", top_k=3)

    col.query.assert_called_once()
    kwargs = col.query.call_args[1]
    assert "query_embeddings" in kwargs
    assert kwargs["n_results"] == 3


@patch("src.retriever.SentenceTransformer")
def test_retrieve_multiple_results(MockST):
    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([[0.1] * 384])
    MockST.return_value = mock_model

    col = _make_mock_collection(
        ["Doc A", "Doc B", "Doc C"],
        [
            {"source": "a.txt", "chunk": 0},
            {"source": "b.txt", "chunk": 1},
            {"source": "c.txt", "chunk": 2},
        ],
        [0.1, 0.4, 0.8],
    )

    r = Retriever(col, "all-MiniLM-L6-v2")
    results = r.retrieve("query", top_k=3)

    assert len(results) == 3
    assert results[0]["distance"] < results[2]["distance"]


@patch("src.retriever.SentenceTransformer")
def test_retrieve_embeds_query(MockST):
    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([[0.5] * 384])
    MockST.return_value = mock_model

    col = _make_mock_collection(["text"], [{"source": "f.txt", "chunk": 0}], [0.2])

    r = Retriever(col, "all-MiniLM-L6-v2")
    r.retrieve("some question")

    mock_model.encode.assert_called_once_with(["some question"])

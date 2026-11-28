
import json
import numpy as np

from config.paths import CHUNKS_PATH, EMBEDDINGS_PATH


def test_embeddings_file_exists():
    assert EMBEDDINGS_PATH.exists()


def test_embedding_structure():
    data = np.load(EMBEDDINGS_PATH)

    assert "chunk_ids" in data
    assert "embeddings" in data


def test_embedding_count():
    data = np.load(EMBEDDINGS_PATH)

    with CHUNKS_PATH.open("r", encoding="utf-8") as file:
        chunks = json.load(file)["chunks"]

    assert len(data["embeddings"]) == len(chunks)


def test_embedding_dimensions():
    data = np.load(EMBEDDINGS_PATH)

    assert data["embeddings"].shape[1] == 1024


def test_chunk_id_alignment():
    data = np.load(EMBEDDINGS_PATH)

    with CHUNKS_PATH.open("r", encoding="utf-8") as file:
        chunks = json.load(file)["chunks"]

    expected_ids = [chunk["chunk_id"] for chunk in chunks]

    assert data["chunk_ids"].tolist() == expected_ids


def test_embeddings_are_finite():
    data = np.load(EMBEDDINGS_PATH)

    assert np.isfinite(data["embeddings"]).all()


def test_embeddings_are_normalized():
    data = np.load(EMBEDDINGS_PATH)

    norms = np.linalg.norm(data["embeddings"], axis=1)

    assert np.allclose(norms, 1.0, atol=1e-5)

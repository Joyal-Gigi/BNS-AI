
import json
import numpy as np

from sentence_transformers import SentenceTransformer

from config.paths import CHUNKS_PATH, EMBEDDINGS_PATH

MODEL_NAME = "BAAI/bge-m3"


def load_retrieval_data():
    # Load legal chunks
    with CHUNKS_PATH.open("r", encoding="utf-8") as file:
        chunks_data = json.load(file)

    chunks = chunks_data["chunks"]

    # Load embeddings
    with np.load(EMBEDDINGS_PATH) as data:
        chunk_ids = data["chunk_ids"].tolist()
        embeddings = data["embeddings"]

    if len(chunk_ids) != len(embeddings):
        raise ValueError("Chunk IDs and embeddings are misaligned.")

    chunk_lookup = {
        chunk["chunk_id"]: chunk
        for chunk in chunks
    }

    if len(chunk_lookup) != len(chunks):
        raise ValueError("Duplicate chunk IDs found.")

    missing_ids = [
        chunk_id for chunk_id in chunk_ids
        if chunk_id not in chunk_lookup
    ]

    if missing_ids:
        raise ValueError(
            f"Some embedding IDs are missing from chunks: {missing_ids[:5]}"
        )

    print(f"Loaded {len(chunks)} legal chunks.")
    print(f"Loaded {len(embeddings)} embeddings.")

    return chunk_ids, embeddings, chunk_lookup


def semantic_search(
    query: str,
    model: SentenceTransformer,
    chunk_ids: list,
    embeddings: np.ndarray,
    chunk_lookup: dict,
    top_k: int = 5,
) -> list[dict]:

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    # Convert the user's question into an embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )[0]

    # Calculate cosine similarity using normalized vectors
    similarity_scores = np.dot(
        embeddings,
        query_embedding,
    )

    # Get indices of the highest-scoring sections
    top_indices = np.argsort(similarity_scores)[::-1][:top_k]

    results = []

    for index in top_indices:
        chunk_id = chunk_ids[index]
        chunk = chunk_lookup[chunk_id]

        results.append({
            "chunk_id": chunk_id,
            "act_id": chunk["act_id"],
            "section_number": chunk["section_number"],
            "chapter_title": chunk["chapter_title"],
            "section_title": chunk["section_title"],
            "text": chunk["text"],
            "similarity_score": float(similarity_scores[index]),
        })

    return results


def main():
    print("Loading BGE-M3 model...")
    model = SentenceTransformer(MODEL_NAME)

    chunk_ids, embeddings, chunk_lookup = load_retrieval_data()

    print("\nNyayaAI Semantic Search")
    print("Type 'exit' to quit.")

    while True:
        query = input("\nEnter your legal question: ").strip()

        if query.lower() == "exit":
            break

        try:
            results = semantic_search(
                query=query,
                model=model,
                chunk_ids=chunk_ids,
                embeddings=embeddings,
                chunk_lookup=chunk_lookup,
                top_k=5,
            )

            print("\nTop matching legal sections:\n")

            for rank, result in enumerate(results, start=1):
                print(f"Rank: {rank}")
                print(f"Chunk ID: {result['chunk_id']}")
                print(f"Act: {result['act_id']}")
                print(f"Section: {result['section_number']}")
                print(f"Title: {result['section_title']}")
                print(
                    f"Similarity: "
                    f"{result['similarity_score']:.4f}"
                )
                print(f"Text: {result['text'][:500]}...")
                print("-" * 70)

        except ValueError as error:
            print(f"Search error: {error}")


if __name__ == "__main__":
    main()

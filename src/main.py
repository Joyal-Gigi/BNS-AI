from sentence_transformers import SentenceTransformer

from src.retrieval.semantic_search import (
    load_retrieval_data,
    semantic_search,
)

from src.generation.ollama_client import generate_answer


EMBEDDING_MODEL = "BAAI/bge-m3"
TOP_K = 5


def main():
    print("=" * 60)
    print("NYAYA AI")
    print("Indian Legal Research Assistant")
    print("=" * 60)

    print("\nLoading BGE-M3 model...")

    model = SentenceTransformer(EMBEDDING_MODEL)

    print("Loading legal corpus and embeddings...")

    chunk_ids, embeddings, chunk_lookup = load_retrieval_data()

    print("\nNyayaAI is ready!")
    print("Type 'exit' to quit.")

    while True:
        question = input("\nAsk your legal question: ").strip()

        if question.lower() == "exit":
            print("\nThank you for using NyayaAI.")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            print("\nSearching relevant legal provisions...")

            results = semantic_search(
                query=question,
                model=model,
                chunk_ids=chunk_ids,
                embeddings=embeddings,
                chunk_lookup=chunk_lookup,
                top_k=TOP_K,
            )

            print("Generating answer using Qwen...\n")

            answer = generate_answer(
                question=question,
                retrieved_sections=results,
            )

            print("=" * 60)
            print("                  NYAYA AI ANSWER")
            print("=" * 60)

            print(answer)

            print("\n" + "=" * 60)
            print("           RETRIEVED LEGAL PROVISIONS")
            print("=" * 60)

            for rank, section in enumerate(results, start=1):
                print(
                    f"\n{rank}. {section['act_id']} "
                    f"- Section {section['section_number']}"
                )
                print(f"   Title: {section['section_title']}")
                print(
                    f"   Similarity: "
                    f"{section['similarity_score']:.4f}"
                )

            print("\n" + "=" * 60)

        except (ValueError, RuntimeError) as error:
            print(f"\nNyayaAI Error: {error}")


if __name__ == "__main__":
    main()
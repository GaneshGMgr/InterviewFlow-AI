# scripts/test_retriever.py

from app.rag.retriever import DocumentRetriever


def main() -> None:
    retriever = DocumentRetriever()

    try:
        question = "What details do I need to provide to book an interview?"

        print("Question:", question)
        print("\nSearching documents...\n")

        results = retriever.retrieve(question, top_k=3)

        for index, result in enumerate(results, start=1):
            payload = result["payload"]

            print(f"Result {index}")
            print("Similarity:", result["score"])
            print("Document:", payload["source"])
            print("Content:", payload["text"])
            print("-" * 50)

    finally:
        retriever.close()


if __name__ == "__main__":
    main()

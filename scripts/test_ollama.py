# scripts/test_ollama.py

from app.llm.model_loader import get_llm


def main() -> None:
    print("Connecting to Ollama...")

    llm = get_llm()

    print("Sending a test message...")

    response = llm.invoke(
        "Reply with one short sentence confirming that you are working."
    )

    print("\nOllama response:")
    print(response.content)


if __name__ == "__main__":
    main()

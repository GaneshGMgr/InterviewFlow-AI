# scripts/test_prompt.py
from langchain_core.messages import AIMessage, HumanMessage

from app.llm.prompts import get_rag_prompt


def main() -> None:
    prompt = get_rag_prompt()

    messages = prompt.format_messages(
        context=(
            "Candidates must provide their name, email address, "
            "preferred interview date, and preferred interview time."
        ),
        chat_history=[
            HumanMessage(
                content="What information do I need to book an interview?"
            ),
            AIMessage(
                content="You need your name, email, date, and time."
            ),
        ],
        question="Do I need to provide my email?",
    )

    print("Generated prompt:\n")

    for message in messages:
        print(f"{message.type.upper()}:")
        print(message.content)
        print("-" * 60)


if __name__ == "__main__":
    main()

# app/rag/generator.py

from langchain_core.messages import BaseMessage

from app.llm.model_loader import get_llm
from app.llm.prompts import get_rag_prompt


class ResponseGenerator:
    """Generate grounded responses using the LLM."""

    def __init__(self) -> None:
        self.llm = get_llm()
        self.prompt = get_rag_prompt()

    def generate(
        self,
        question: str,
        context: str,
        chat_history: list[BaseMessage] | None = None,
    ) -> str:
        """Generate an answer using document context and chat history."""

        messages = self.prompt.format_messages(
            context=context,
            chat_history=chat_history or [],
            question=question,
        )

        response = self.llm.invoke(messages)

        return str(response.content)

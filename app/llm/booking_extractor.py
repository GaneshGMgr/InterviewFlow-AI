# app/llm/booking_extractor.py

from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.llm.model_loader import get_llm
from app.schemas.booking import BookingDetails


class BookingExtractor:
    """Extract interview booking details from conversation messages."""

    def __init__(self) -> None:
        self.llm = get_llm()

        self.parser = PydanticOutputParser(pydantic_object=BookingDetails)

        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """
You extract interview booking details from conversations.

Extract these four fields:
- candidate_name
- email
- preferred_date
- preferred_time

STRICT RULES:

1. Extract information only when the candidate explicitly
   provides it in their messages.

2. Do not invent, guess, or assume missing information.

3. Do not treat information suggested by the assistant
   as information provided by the candidate.

4. Use previous user messages to recover details already
   provided by the candidate.

5. If a field has not been provided, return null.

6. Preserve the candidate's preferred date and time
   as expressed in the conversation.

7. Return only the structured data in the required format.

{format_instructions}
                    """,
                ),
                MessagesPlaceholder(variable_name="chat_history"),
                (
                    "human",
                    "Extract booking details from this message:\n{message}",
                ),
            ]
        )

        self.chain = self.prompt | self.llm | self.parser

    def extract(
        self,
        message: str,
        chat_history: list[BaseMessage] | None = None,
    ) -> BookingDetails:
        user_history = [
            item
            for item in (chat_history or [])
            if isinstance(item, HumanMessage)
        ]

        return self.chain.invoke(
            {
                "message": message,
                "chat_history": user_history,
                "format_instructions": self.parser.get_format_instructions(),
            }
        )
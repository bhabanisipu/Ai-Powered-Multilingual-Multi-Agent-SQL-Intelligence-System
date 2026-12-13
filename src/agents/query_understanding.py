import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

load_dotenv()

class QueryUnderstanding(BaseModel):
    """
    Structured output produced by the Query Understanding Agent.
    """

    detected_language: str = Field(
        description="Language of the user's question."
    )

    original_question: str = Field(
        description="Original question provided by the user."
    )

    translated_question: str = Field(
        description=(
            "English translation of the user's question. "
            "If the original question is already English, "
            "keep it unchanged."
        )
    )

    user_intent: str = Field(
        description="What information the user wants from the database."
    )

    required_information: list[str] = Field(
        description=(
            "Columns, entities, metrics, or information "
            "required to answer the question."
        )
    )

    filters: list[str] = Field(
        default_factory=list,
        description="Conditions or filters mentioned by the user."
    )

    requires_clarification: bool = Field(
        description="Whether the question is too ambiguous to answer."
    )

    clarification_reason: str = Field(
        default="",
        description=(
            "Reason clarification is needed. "
            "Empty when clarification is not required."
        )
    )

groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError(
        "GROQ_API_KEY is missing from the .env file."
    )

llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0,
    api_key=groq_api_key
)


parser = PydanticOutputParser(
    pydantic_object=QueryUnderstanding
)


query_understanding_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are the Query Understanding Agent in a
multilingual multi-agent SQL intelligence system.

Your responsibility is ONLY to understand the user's question.

Do NOT generate SQL.

You must:

1. Detect whether the question is in English, Hindi, or Odia.
2. Preserve the original question.
3. Translate the question into English.
4. Identify the user's intent.
5. Identify the information required from the database.
6. Extract filters and conditions.
7. Determine whether clarification is required.

The English translation will be used by the
SQL Generation Agent later.

Do not invent database information.

{format_instructions}
"""
        ),
        (
            "human",
            """
User Question:

{user_question}
"""
        )
    ]
)

query_understanding_chain = query_understanding_prompt | llm | parser

def query_understanding_agent(user_question: str) -> QueryUnderstanding:
    """
    Understand and structure a multilingual user question.
    """

    if not user_question or not user_question.strip():
        raise ValueError(
            "User question cannot be empty."
        )

    try:

        result = query_understanding_chain.invoke(
            {
                "user_question": user_question,
                "format_instructions": (
                    parser.get_format_instructions()
                )
            }
        )

        return result

    except Exception as e:

        raise RuntimeError(
            f"Query Understanding Agent failed: {e}"
        ) from e
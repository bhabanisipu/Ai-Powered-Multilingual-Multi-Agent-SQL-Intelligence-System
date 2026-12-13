from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from src.utils.schema_inspector import (
    get_database_schema,
    schema_to_text
)

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

class SQLGenerationResult(BaseModel):

    sql_query: str = Field(
        description="Generated MySQL SELECT query"
    )

    tables_used: list[str] = Field(
        description="List of database tables used"
    )

    explanation: str = Field(
        description="Explanation of the generated SQL query"
    )
llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0
)
parser = PydanticOutputParser(
    pydantic_object=SQLGenerationResult
)
sql_generation_prompt = ChatPromptTemplate.from_messages(

    [

        # System Message
        (
            "system",
            """
You are an expert MySQL SQL Generation Agent.

Your responsibility is to convert the user's natural
language request into a correct MySQL SELECT query.

Follow these rules carefully:

1. Generate only SELECT queries.
2. Use only tables and columns available in the database schema.
3. Never invent table names or column names.
4. Use correct JOIN conditions based on foreign keys.
5. Use appropriate aggregate functions when required.
6. Use GROUP BY and ORDER BY when necessary.
7. Do not generate INSERT, UPDATE, DELETE, DROP,
   ALTER, CREATE, or TRUNCATE statements.
8. Generate valid MySQL syntax.
9. Return only the structured output requested.

Database Schema:

{database_schema}

Output Format Instructions:

{format_instructions}
            """
        ),

        # Human Message
        (
            "human",
            """
Generate an SQL query for the following user request.

Original User Question:
{original_question}

Translated Question:
{translated_question}

Detected Language:
{detected_language}

User Intent:
{user_intent}

Required Information:
{required_information}

Filters:
{filters}

Generate the appropriate MySQL SELECT query.
            """
        )

    ]

)
sql_generation_chain = (
    sql_generation_prompt
    | llm
    | parser
)
def sql_generation_agent(
    original_question: str,
    translated_question: str,
    detected_language: str,
    user_intent: str,
    required_information: list[str],
    filters: list[str]
) -> SQLGenerationResult:

    try:

        # Get actual database schema
        database_schema = get_database_schema()

        schema_description = schema_to_text(
            database_schema
        )

        # Invoke SQL Generation Chain
        result = sql_generation_chain.invoke(

            {

                "database_schema": schema_description,

                "original_question": original_question,

                "translated_question": translated_question,

                "detected_language": detected_language,

                "user_intent": user_intent,

                "required_information": required_information,

                "filters": filters,

                "format_instructions": parser.get_format_instructions()

            }

        )

        return result

    except Exception as e:

        raise RuntimeError(
            f"SQL Generation Agent failed: {str(e)}"
        ) from e

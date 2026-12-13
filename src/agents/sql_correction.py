import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

from src.utils.schema_inspector import get_database_schema, schema_to_text

load_dotenv()

class SQLCorrectionResult(BaseModel):
    """
    Structured output produced by the SQL Correction Agent.
    """
    corrected_sql: str = Field(
        description=(
            "Corrected and valid MySQL SELECT query."
        )
    )
    correction_explanation: str = Field(
        description=(
            "Explanation of what was wrong with the "
            "previous SQL query and how it was corrected."
        )
    )
    optimization_suggestions: list[str] = Field(
        default_factory=list,
        description=(
            "Possible SQL optimization suggestions. "
            "Do not invent indexes or database changes."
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

parser = PydanticOutputParser(pydantic_object=SQLCorrectionResult)

sql_correction_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are the SQL Correction and Optimization Agent
in a multilingual multi-agent SQL intelligence system.

Your responsibility is to correct a failed SQL query.

You receive:

1. The user's original question.
2. The English-translated question.
3. The database schema.
4. The failed SQL query.
5. The database error message.

Your job is to analyze the failure and generate
a corrected SQL query.

IMPORTANT RULES:

1. Generate ONLY a read-only SELECT query.
2. Never generate INSERT.
3. Never generate UPDATE.
4. Never generate DELETE.
5. Never generate DROP.
6. Never generate ALTER.
7. Never generate CREATE.
8. Never generate TRUNCATE.
9. Never generate multiple SQL statements.
10. Use only tables that exist in the provided schema.
11. Use only columns that exist in the provided schema.
12. Carefully inspect the foreign-key relationships.
13. Correct incorrect column names.
14. Correct incorrect table names.
15. Correct invalid JOIN conditions.
16. Correct aggregation errors.
17. Correct GROUP BY problems.
18. Correct ORDER BY problems.
19. Correct MySQL syntax errors.
20. Preserve the user's original intent.
21. Do not execute the SQL query.
22. Do not directly answer the user.
23. Do not invent database information.

Optimization suggestions must be realistic.

Do not claim that an index exists unless it is
shown in the provided schema.

The database schema is the source of truth.

DATABASE SCHEMA:

{database_schema}

USER QUESTION:

Original Question:
{original_question}

Translated Question:
{translated_question}

FAILED SQL QUERY:

{failed_sql}

DATABASE ERROR:

{database_error}

{format_instructions}
"""
        )
    ]
)

sql_correction_chain = (
    sql_correction_prompt
    | llm
    | parser
)

def sql_correction_agent(
    original_question: str,
    translated_question: str,
    failed_sql: str,
    database_error: str
) -> SQLCorrectionResult:
    """
    Correct a failed SQL query using the actual
    database schema and MySQL error message.
    """
    if not original_question or not original_question.strip():
        raise ValueError(
            "Original question cannot be empty."
        )
    if not translated_question or not translated_question.strip():
        raise ValueError(
            "Translated question cannot be empty."
        )
    if not failed_sql or not failed_sql.strip():
        raise ValueError(
            "Failed SQL query cannot be empty."
        )
    if not database_error or not database_error.strip():
        raise ValueError(
            "Database error cannot be empty."
        )
    try:
        database_schema = get_database_schema()

        schema_text = schema_to_text(
            database_schema
        )
        result = sql_correction_chain.invoke(
            {
                "database_schema": schema_text,
                "original_question": original_question,
                "translated_question": translated_question,
                "failed_sql": failed_sql,
                "database_error": database_error,
                "format_instructions": (
                    parser.get_format_instructions()
                )
            }
        )
        return result
    except Exception as e:

        raise RuntimeError(
            f"SQL Correction Agent failed: {e}"
        ) from e
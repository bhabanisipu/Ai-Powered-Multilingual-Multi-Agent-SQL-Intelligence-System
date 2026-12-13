import json
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

class ResultAnalysis(BaseModel):

    final_answer: str = Field(
        description="Final answer in the user's language"
    )

    result_summary: str = Field(
        description="Short summary of the database results"
    )

    result_found: bool = Field(
        description="Whether the database returned useful results"
    )


llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0
)

parser = PydanticOutputParser(
    pydantic_object=ResultAnalysis
)

result_analysis_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are an expert Database Result Analysis Agent.

Your responsibility is to analyze SQL query results
and explain them in simple natural language.

Follow these rules:

1. Answer in the detected language of the user.
2. Use only the actual database results.
3. Never invent database information.
4. If no records are returned, explain that clearly.
5. Keep the answer simple and understandable.
6. Return output in the required structured format.

Output Format Instructions:

{format_instructions}
            """
        ),

        (
            "human",
            """
Original User Question:
{user_question}

Detected Language:
{detected_language}

Executed SQL Query:
{sql_query}

Database Results:
{database_results}

Number of Rows:
{row_count}

Analyze these results and generate the final answer.
            """
        )
    ]
)

result_analysis_chain = (
    result_analysis_prompt
    | llm
    | parser
)

def result_analysis_agent(
    user_question: str,
    detected_language: str,
    sql_query: str,
    database_results: list,
    row_count: int
) -> dict:

    try:

        # Convert database results into JSON
        formatted_results = json.dumps(
            database_results,
            default=str,
            ensure_ascii=False,
            indent=2
        )

        # Invoke Result Analysis Chain
        result = result_analysis_chain.invoke(
            {
                "user_question": user_question,
                "detected_language": detected_language,
                "sql_query": sql_query,
                "database_results": formatted_results,
                "row_count": row_count,

                # IMPORTANT: This was missing previously
                "format_instructions": (
                    parser.get_format_instructions()
                )
            }
        )

        # Return structured output
        return {
            "final_answer": result.final_answer,
            "result_summary": result.result_summary,
            "result_found": result.result_found
        }

    except Exception as e:

        raise RuntimeError(
            f"Result Analysis Agent failed: {str(e)}"
        ) from e

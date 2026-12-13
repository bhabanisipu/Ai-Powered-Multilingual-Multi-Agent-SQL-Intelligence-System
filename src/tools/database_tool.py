import re
from typing import Any

from langchain_core.tools import tool
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.database.connection import engine

def validate_sql_query(sql_query: str) -> tuple[bool, str]:
    """
    Validate a SQL query before sending it to MySQL.

    Only read-only SELECT queries are allowed.
    """

    if not sql_query or not sql_query.strip():
        return False, "SQL query cannot be empty."

    # Remove SQL comments
    query = re.sub(
        r"/\*.*?\*/",
        "",
        sql_query,
        flags=re.DOTALL
    )

    query = re.sub(
        r"--.*?$|#.*?$",
        "",
        query,
        flags=re.MULTILINE
    )

    query = query.strip()

    if not query:
        return False, "SQL query cannot be empty."

    normalized_query = query.upper()

    if not normalized_query.startswith("SELECT"):
        return False, "Only SELECT queries are allowed."


    query_without_final_semicolon = normalized_query.rstrip(";").strip()

    if ";" in query_without_final_semicolon:
        return False, "Multiple SQL statements are not allowed."


    forbidden_keywords = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "CREATE",
        "TRUNCATE",
        "REPLACE",
        "GRANT",
        "REVOKE",
        "CALL",
        "EXECUTE"
    ]

    for keyword in forbidden_keywords:

        pattern = rf"\b{keyword}\b"

        if re.search(pattern, normalized_query):
            return False, (
                f"Forbidden SQL keyword detected: {keyword}"
            )

    return True, "SQL validation successful."


@tool
def execute_sql_tool(sql_query: str) -> dict[str, Any]:
    """
    Execute a validated read-only SQL SELECT query

    Args:
        sql_query: SQL SELECT query to execute.

    Returns:
        Dictionary containing execution status,
        query results, row count, and error information.
    """

    is_valid, validation_message = validate_sql_query(
        sql_query
    )

    if not is_valid:

        return {
            "success": False,
            "data": None,
            "row_count": 0,
            "error": validation_message
        }

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text(sql_query)
            )

            # Get column names
            columns = list(result.keys())

            # Get rows
            rows = result.fetchall()

            # Convert SQLAlchemy rows into dictionaries
            data = [
                dict(zip(columns, row))
                for row in rows
            ]

            return {
                "success": True,
                "data": data,
                "row_count": len(data),
                "error": None
            }

    except SQLAlchemyError as e:

        return {
            "success": False,
            "data": None,
            "row_count": 0,
            "error": str(e)
        }

    except Exception as e:

        return {
            "success": False,
            "data": None,
            "row_count": 0,
            "error": str(e)
        }

if __name__ == "__main__":

    print("Tool Name:")
    print(execute_sql_tool.name)

    print("\nTool Description:")
    print(execute_sql_tool.description)
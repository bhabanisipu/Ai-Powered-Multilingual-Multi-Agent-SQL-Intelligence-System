from typing import Any, Optional,TypedDict

class SQLAgentState(TypedDict):
    """
    Shared state used by all the agents in the langgraph workflow.
    """
    user_question: str

    # Agent 1 - Query Understanding
    detected_language: str
    translated_question: str
    user_intent: str
    required_information: list[str]
    filters: list[str]
    requires_clarification: bool
    clarification_reason: str

    # Agent 2 - SQL Generation
    sql_query: str
    tables_used: list[str]
    sql_explanation: str

    # Agent 3 - SQL Execution
    execution_success: bool
    database_results: Any
    row_count: int
    sql_error: Optional[str]

    # Agent 4 - SQL Correction
    corrected_sql: str
    correction_explanation: str
    optimization_suggestions: list[str]

    # Agent 5 - Result Analysis
    final_answer: str
    result_summary: str
    result_found: bool

    # Retry Control
    retry_count: int
    max_retries: int
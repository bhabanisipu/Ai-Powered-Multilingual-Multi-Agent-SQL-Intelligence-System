from langgraph.graph import StateGraph,START,END

from src.graph.state import SQLAgentState

from src.agents.query_understanding import query_understanding_agent
from src.agents.sql_generation import sql_generation_agent
from src.agents.sql_execution import sql_execution_agent
from src.agents.sql_correction import sql_correction_agent
from src.agents.result_analysis import result_analysis_agent


# Agent 1 Node
def query_understanding_node(state: SQLAgentState) -> SQLAgentState:
    """
    Node for Agent 1: Query Understanding
    """
    result = query_understanding_agent(
        state["user_question"]
    )

    return {
        "detected_language":result.detected_language,
        "translated_question":result.translated_question,
        "user_intent":result.user_intent,
        "required_information":result.required_information,
        "filters":result.filters,
        "requires_clarification":(result.requires_clarification),
        "clarification_reason":(result.clarification_reason)
    }

# Agent 2 Node
def sql_generation_node(state: SQLAgentState) -> SQLAgentState:
    result = sql_generation_agent(
        original_question=state['user_question'],
        translated_question=state['translated_question'],
        detected_language=state['detected_language'],
        user_intent=state["user_intent"],
        required_information=(state["required_information"]),
        filters=state.get("filters", [])
    )
    return {
        "sql_query": result.sql_query,
        "tables_used": result.tables_used,
        "sql_explanation": result.explanation
    }

# Agent 3 Node
def sql_execution_node(state: SQLAgentState) -> SQLAgentState:
    sql_to_execute = state.get("corrected_sql")
    if not sql_to_execute:
        sql_to_execute = state.get("sql_query")

    if not sql_to_execute:
        return {
            "execution_success": False,
            "database_results": None,
            "row_count": 0,
            "sql_error": ("No SQL query available for execution.")
        }
    result = sql_execution_agent(
        sql_to_execute
    )
    if result["success"]:
        return {
            "execution_success": True,
            "database_results": result["data"],
            "row_count": result["row_count"],
            "sql_error": None,
            "sql_query": sql_to_execute
        }
    current_retry_count = state.get("retry_count",0)
    return {
        "execution_success": False,
        "database_results": None,
        "row_count": 0,
        "sql_error": result["error"],
        "retry_count": current_retry_count + 1,
        "sql_query": sql_to_execute
    }

# Agent 4 Node
def sql_correction_node(state: SQLAgentState) -> SQLAgentState:
    result = sql_correction_agent(
        original_question=state["user_question"],
        translated_question=state["translated_question"],
        failed_sql=state["sql_query"],
        database_error=state["sql_error"]
    )
    return {
        "corrected_sql": result.corrected_sql,
        "correction_explanation": (
            result.correction_explanation
        ),
        "optimization_suggestions": (
            result.optimization_suggestions
        )
    }

# Agent 5 Node
def result_analysis_node(state: SQLAgentState) -> SQLAgentState:
    if not state.get(
        "execution_success",
        False
    ):
        return {
            "final_answer": (
                "I was unable to retrieve the requested "
                "information because the SQL query could "
                "not be successfully executed after the "
                "allowed correction attempts."
            ),
            "result_summary": (
                "SQL execution failed after maximum retries."
            ),
            "result_found": False
        }
    result = result_analysis_agent(
        user_question=state["user_question"],
        detected_language=state["detected_language"],
        sql_query=state["sql_query"],
        database_results=state["database_results"],
        row_count=state["row_count"]
    )
    return {
        "final_answer": result["final_answer"],
        "result_summary": result["result_summary"],
        "result_found": result["result_found"]
    }

# Execution Router
def execution_router(state: SQLAgentState) -> str:
    """
    Decide where the workflow should go after sql execution.
    """
    if state.get("execution_success",False):
        return "success"
    if state.get("retry_count",0) < state.get("max_retries",3):
        return "error"
    return "max_retries_reached"


# Create Langgraph Workflow

workflow = StateGraph(SQLAgentState)

# Add Node
workflow.add_node(
    "query_understanding",
    query_understanding_node
)

workflow.add_node(
    "sql_generation",
    sql_generation_node
)

workflow.add_node(
    "sql_execution",
    sql_execution_node
)

workflow.add_node(
    "sql_correction",
    sql_correction_node
)

workflow.add_node(
    "result_analysis",
    result_analysis_node
)

# ADD EDGE
workflow.add_edge(
    START,
    "query_understanding"
)
workflow.add_edge(
    "query_understanding",
    "sql_generation"
)
workflow.add_edge(
    "sql_generation",
    "sql_execution"
)

workflow.add_conditional_edges(
    "sql_execution",
    execution_router,
    {
        "success": "result_analysis",
        "error": "sql_correction",
        "max_retries_reached": "result_analysis"
    }
)

workflow.add_edge(
    "sql_correction",
    "sql_execution"
)

workflow.add_edge(
    "result_analysis",
    END
)

app = workflow.compile()


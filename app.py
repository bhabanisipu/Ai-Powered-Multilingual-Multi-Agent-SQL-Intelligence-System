import streamlit as st
import pandas as pd

from src.graph.workflow import app

st.set_page_config(
    page_title="Multi-Agent SQL Intelligence",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Multilingual Multi-Agent SQL Intelligence System")

st.markdown(
    """
    Ask questions about your e-commerce database in
    **English, Hindi, or Odia**.

    The AI agents will understand your question, generate SQL,
    execute it, correct SQL errors when possible, and explain
    the database results.
    """
)

st.divider()

with st.sidebar:

    st.header("⚙️ Settings")

    max_retries = st.number_input(
        "Maximum SQL correction attempts",
        min_value=1,
        max_value=5,
        value=3,
        step=1
    )

    st.divider()

    st.subheader("Available Languages")

    st.write("🇬🇧 English")
    st.write("🇮🇳 Hindi")
    st.write("🇮🇳 Odia")

    st.divider()

    st.subheader("AI Agents")

    st.write("1. Query Understanding")
    st.write("2. SQL Generation")
    st.write("3. SQL Validation & Execution")
    st.write("4. SQL Correction & Optimization")
    st.write("5. Result Analysis")

st.subheader("💡 Example Questions")

examples = [
    "How many customers are registered in each city?",
    "Which products have stock quantity less than 10?",
    "What is the total revenue generated from all orders?",
    "Which product category generated the highest revenue?",
    "Which customer placed the highest number of orders?"
]

selected_question = st.selectbox(
    "Choose an example question",
    ["Select a question"] + examples
)


user_question = st.text_area(
    "Enter your question",
    value=(
        selected_question
        if selected_question != "Select a question"
        else ""
    ),
    height=100,
    placeholder=(
        "Ask your database question in English, Hindi, or Odia..."
    )
)

if st.button(
    "🚀 Analyze Database",
    type="primary",
    use_container_width=True
):

    if not user_question.strip():

        st.warning("Please enter a question.")

    else:

        initial_state = {
            "user_question": user_question.strip(),
            "retry_count": 0,
            "max_retries": int(max_retries)
        }

        try:

            with st.spinner(
                "AI agents are processing your question..."
            ):

                final_state = app.invoke(initial_state)

            st.success("Analysis completed!")

            st.subheader("💬 Final Answer")

            st.write(
                final_state.get(
                    "final_answer",
                    "No final answer generated."
                )
            )

            st.subheader("📊 Execution Summary")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Detected Language",
                    final_state.get(
                        "detected_language",
                        "Unknown"
                    )
                )

            with col2:
                st.metric(
                    "Rows Retrieved",
                    final_state.get("row_count", 0)
                )

            with col3:
                st.metric(
                    "Correction Attempts",
                    final_state.get("retry_count", 0)
                )

            st.write(
                "Execution Status:",
                "✅ Success"
                if final_state.get("execution_success")
                else "❌ Failed"
            )

            st.subheader("📝 Generated SQL")

            st.code(
                final_state.get("sql_query", ""),
                language="sql"
            )

            st.write("**Tables Used:**")

            st.write(
                ", ".join(
                    final_state.get("tables_used", [])
                )
            )

            st.subheader("🗄️ Database Results")

            database_results = final_state.get(
                "database_results"
            )

            if database_results:

                result_df = pd.DataFrame(
                    database_results
                )

                st.dataframe(
                    result_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No database records were returned.")

            if final_state.get("correction_explanation"):

                with st.expander(
                    "🔧 SQL Correction Details"
                ):

                    st.write(
                        final_state["correction_explanation"]
                    )

                    st.subheader("Corrected SQL")

                    st.code(
                        final_state.get(
                            "corrected_sql",
                            ""
                        ),
                        language="sql"
                    )

                    suggestions = final_state.get(
                        "optimization_suggestions",
                        []
                    )

                    if suggestions:

                        st.subheader(
                            "Optimization Suggestions"
                        )

                        for suggestion in suggestions:
                            st.write(f"- {suggestion}")

            with st.expander("View Technical Details"):

                st.write("**Translated Question:**")

                st.write(
                    final_state.get(
                        "translated_question",
                        ""
                    )
                )

                st.write("**User Intent:**")

                st.write(
                    final_state.get(
                        "user_intent",
                        ""
                    )
                )

                st.write("**SQL Explanation:**")

                st.write(
                    final_state.get(
                        "sql_explanation",
                        ""
                    )
                )

                st.write("**Result Summary:**")

                st.write(
                    final_state.get(
                        "result_summary",
                        ""
                    )
                )

        except Exception as e:

            st.error(
                f"An error occurred while processing your question: {e}"
            )

# Multilingual Multi-Agent SQL Intelligence System

An Agentic AI-powered application that allows users to interact with a MySQL database using natural language in **English, Hindi, and Odia**. It uses multiple specialized AI agents coordinated through LangGraph to understand questions, generate SQL queries, execute them, automatically correct SQL errors, and provide human-readable answers.

## 🚀 Project Overview

In many organizations, business users depend on SQL developers or data analysts to retrieve information from databases. Users who do not know SQL may find it difficult to access business data independently.

This project solves that problem by allowing users to ask questions in their preferred language. The multi-agent system understands the request, generates SQL using the actual database schema, executes the query, handles SQL errors through an automatic correction loop, and explains the results in natural language.

## ✨ Key Features

- **Multilingual Query Understanding:** Understands user questions in English, Hindi, and Odia.
- **Multi-Agent Architecture:** Uses five specialized AI agents for different tasks.
- **Automatic SQL Generation:** Converts natural-language questions into MySQL SELECT queries.
- **Database Schema Inspection:** Dynamically retrieves database tables, columns, primary keys, and foreign keys.
- **SQL Validation & Execution:** Validates and executes SQL queries against MySQL.
- **Self-Correction Mechanism:** Automatically detects SQL execution errors and attempts to correct queries.
- **Result Analysis:** Converts database results into understandable natural-language responses.
- **LangGraph Workflow:** Coordinates agents and manages conditional routing and retry loops.
- **Interactive Streamlit UI:** Provides a simple interface for asking questions and viewing results.

## 🧠 Multi-Agent Architecture

The system consists of five specialized agents:

| Agent | Responsibility |
|---|---|
| Query Understanding Agent | Detects language, understands user intent, and extracts required information and filters. |
| SQL Generation Agent | Generates MySQL queries using the actual database schema. |
| SQL Validation & Execution Agent | Validates SQL queries and executes them against MySQL. |
| SQL Correction & Optimization Agent | Corrects failed SQL queries and provides optimization suggestions. |
| Result Analysis Agent | Analyzes database results and generates natural-language answers. |

## 🔄 Workflow Architecture

```text
                 START
                   |
                   v
          Query Understanding
                   |
                   v
             SQL Generation
                   |
                   v
          SQL Validation &
              Execution
                   |
             +-----+-----+
             |           |
          SUCCESS       ERROR
             |           |
             v           v
       Result Analysis  SQL Correction
             |           |
             v           |
             END <-------+
                  Retry
```

The workflow includes a configurable retry limit to prevent endless SQL correction loops.

## 🛠️ Technologies Used

- **Programming Language:** Python
- **LLM Provider:** Groq
- **LLM Model:** Qwen
- **AI Framework:** LangChain
- **Agent Orchestration:** LangGraph
- **Database:** MySQL
- **Database Integration:** SQLAlchemy, PyMySQL
- **Frontend:** Streamlit
- **Data Validation:** Pydantic
- **Environment Management:** Python venv
- **Monitoring:** LangSmith

## 📁 Project Structure

```text
Multilingual_Multi_Agent_SQL_System/
│
├── notebooks/
│   ├── 01_database_connection.ipynb
│   ├── 02_query_understanding_agent.ipynb
│   ├── 03_sql_generation_agent.ipynb
│   ├── 04_sql_validation_execution_agent.ipynb
│   ├── 05_sql_correction_optimization_agent.ipynb
│   ├── 06_result_analysis_agent.ipynb
│   └── 07_multi_agent_langgraph_workflow.ipynb
│
├── src/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── query_understanding.py
│   │   ├── sql_generation.py
│   │   ├── sql_execution.py
│   │   ├── sql_correction.py
│   │   └── result_analysis.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   └── connection.py
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   └── database_tool.py
│   │
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── state.py
│   │   └── workflow.py
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   └── schema_inspector.py
│   │
│   └── __init__.py
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
```

```bash
cd Multilingual_Multi_Agent_SQL_System
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=ecommerce_ai

GROQ_API_KEY=your_groq_api_key

LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key
LANGCHAIN_PROJECT=multilingual-multi-agent-sql
```

Replace the placeholder values with your actual credentials.

### 6. Configure MySQL Database

Create or configure the MySQL database named `ecommerce_ai` and ensure it contains the expected tables:

- customers
- categories
- products
- orders
- order_items

The application inspects the existing schema dynamically. It does not need to modify the database structure.

### 7. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 💬 Example Queries

**English:**
- How many customers are registered in each city?
- Which products have stock quantity less than 10?
- What is the total revenue generated from all orders?
- Which product category generated the highest revenue?

**Hindi:**
- प्रत्येक शहर में कितने ग्राहक पंजीकृत हैं?

**Odia:**
- ପ୍ରତ୍ୟେକ ସହରରେ କେତେ ଗ୍ରାହକ ପଞ୍ଜୀକୃତ ଅଛନ୍ତି?

## 🔐 Database Safety

- The current implementation is designed for read-only SQL SELECT queries.
- SQL validation is performed before query execution.
- Multiple SQL statements and common data-modification operations are rejected.
- The existing database tables and records are not intentionally modified by the application.

**Security note:** Application-level SQL validation is not a complete security boundary. For real deployments, use a dedicated MySQL account with SELECT-only permissions, query limits, and execution timeouts.

## 🎯 Project Objectives

- Reduce dependency on manual SQL query writing.
- Enable non-technical users to access database information.
- Support multilingual database interaction.
- Improve SQL reliability through automatic error correction.
- Demonstrate multi-agent collaboration using LangGraph.

## 🔮 Future Enhancements

- Human-in-the-loop SQL approval.
- Conversational memory for follow-up questions.
- Advanced SQL query optimization.
- Role-based database access.
- Support for additional languages.
- Business data visualization and dashboards.

## 👨‍💻 Author

**Bhabani Sankar Sahoo**

Generative AI | Agentic AI | Python | LangGraph | Machine Learning

---

**If you find this project useful, consider giving the repository a star!**
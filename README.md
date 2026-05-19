# Text-to-SQL Studio

A high-performance, unified natural language interface to PostgreSQL databases using state-of-the-art LLM pipelines. This repository contains a complete workspace designed to generate, validate, and execute read-only SQL queries on the **ClassicModels** database.

Features a side-by-side implementation of two different modern AI architectures:
1. **Rule-Based Prompt Chaining** (powered by OpenAI `gpt-4o-mini`).
2. **Self-Correcting Agentic State Graph** (powered by Google Gemini `gemini-2.5-flash` and built on **LangGraph**).

---

## 📂 Project Structure

The project has been restructured for maximum modularity, separation of concerns, and clean architectural design. Below is the active workspace layout:

```text
.
├── app/                              # Core application source directory
│   ├── core/                         # Core database, configuration, and security modules
│   │   ├── config.py                 # Environment variables & DB URL loaders
│   │   ├── database.py               # Raw and wrapped execution of SQL queries
│   │   └── security.py               # SQL safety and anti-injection validation logic
│   ├── pipelines/                    # Text-to-SQL pipeline workflows
│   │   ├── agentic/                  # Task 4: Self-correcting LangGraph Agent
│   │   │   ├── agents/               # Individual node agents (planner, validator, executor, etc.)
│   │   │   │   ├── executor.py       # Handles native database execution
│   │   │   │   ├── llm.py            # Unified Google GenAI LLM factory
│   │   │   │   ├── planner.py        # Logical query planning & discovery nodes
│   │   │   │   ├── sql_generator.py  # Primary LLM SQL query synthesis
│   │   │   │   ├── summarizer.py     # Converts raw tuples to clean natural language
│   │   │   │   └── validator.py      # Double-checks generated SQL using Gemini & Schema
│   │   │   └── workflow.py           # LangGraph StateGraph & conditional edge definitions
│   │   └── prompt_chaining/          # Task 3: Rules-based prompt chaining
│   │       ├── executor.py           # Top-level prompt chaining controller with 1-shot retry
│   │       └── sql_generator.py      # Decomposition and generation prompts using OpenAI
│   ├── prompts/                      # Pure text LLM instructions & system prompts
│   │   ├── planner.txt               # Logical planner instructions
│   │   ├── sql_generator.txt         # SQL generation instructions
│   │   ├── sql_validator.txt         # SQL validator and error auto-corrector
│   │   ├── summarizer.txt            # Synthesizer instructions
│   │   └── templates.py              # System prompt and database schema templates
│   ├── api.py                        # Unified FastAPI service exposing standard endpoints
│   ├── evaluate.py                   # Command-line benchmark comparing both pipelines
│   └── ui.py                         # Premium Streamlit web dashboard interface
├── benchmarks/                       # Task 1 & Task 2 deliverable datasets
│   ├── task1_benchmark.csv           # 50 NL benchmark queries, ground truth SQL, & explanations
│   ├── task1_ground_truth.sql        # Executable SQL queries for reference
│   └── task2_decomposition.csv       # Step-by-step logical planning & decomposition database
├── data/                             # Data storage
│   └── seed.sql                      # ClassicModels database seed script
├── logs/                             # Runtime pipeline logs
│   └── query_logs.json               # Prompt chaining execution & retry logs
├── Dockerfile                        # Multi-service build specification
├── docker-compose.yml                # Integrated Postgres, FastAPI, and Streamlit composition
├── LICENSE                           # Project open-source license
├── pyproject.toml                    # Formatting, dependencies, and linter configurations
├── requirements.txt                  # Python dependencies
├── sql_questions_only.csv            # Clean list of questions only for testing
└── Week3_Assignment.pdf              # Original assignment guidelines and rubric
```

---

## ⚡ Quick Start (Docker Compose)

The easiest way to stand up the entire system (Database, FastAPI Backend, and Streamlit Web UI) in a unified environment is using Docker Compose.

### 1. Set Up Environment Variables
Create a `.env` file in the root directory by copying the template:
```bash
cp .env.example .env
```
Ensure you add your actual keys:
* `GEMINI_API_KEY`: obtained from [Google AI Studio](https://aistudio.google.com/app/apikey).
* `OPENAI_API_KEY`: obtained from [OpenAI Developer Platform](https://platform.openai.com/api-keys).

### 2. Launch the Services
Build and start all services in detached mode:
```bash
docker-compose up --build -d
```

This starts three containers:
1. **`db`** (PostgreSQL): Running on port `5438`. It is automatically initialized and seeded using `data/seed.sql`.
2. **`api`** (FastAPI): Running on port `8002`. Exposes the REST API.
3. **`ui`** (Streamlit): Running on port `8502`. Provides the web dashboard.

> [!NOTE]
> Database initialization can take a few seconds. The API and UI services will wait until the database health check passes.

---

## 🛠️ Local Development Setup

If you prefer to run services natively or develop locally, follow these steps:

### 1. Create and Activate Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Set Up the Local Database
Run the PostgreSQL container standalone to provide the database:
```bash
docker-compose up -d db
```
The database will be available at `localhost:5438` with username `postgres`, password `postgres`, and database name `classicmodels`.

### 3. Run the FastAPI Server
Launch the unified backend API service locally on port `8002`:
```bash
uvicorn app.api:app --reload --port 8002
```

### 4. Run the Streamlit Dashboard
Launch the web interface locally on port `8501`:
```bash
streamlit run app/ui.py
```

---

## 🚀 Architectural Pipelines

### 🔗 Pipeline 1: Task 3 - Rules-Based Prompt Chaining (OpenAI)
A step-by-step structured workflow using **OpenAI `gpt-4o-mini`** enforcing sequential rules:
1. **Decompose Query**: The natural-language question is converted to structured intent, join tables, and filtering conditions in JSON.
2. **Generate SQL**: Pure PostgreSQL `SELECT` queries are drafted based on the JSON decomposition.
3. **Security Check**: Queries are validated against local anti-injection rules (restricting execution to `SELECT` and `WITH`).
4. **Execution**: Queries are run against the database.
5. **Self-Correction**: If a database syntax error occurs, a single-attempt retry mechanism takes the error message and query, refines it, and re-executes.
6. **Logging**: Detailed process inputs/outputs are appended to `logs/query_logs.json`.

### 🧠 Pipeline 2: Task 4 - Self-Correcting Agentic State Graph (Gemini)
A state-of-the-art agentic loop built on **LangGraph** using **Google Gemini `gemini-2.5-flash`**:
```mermaid
graph TD
    Start([User Question]) --> SD[Schema Discovery]
    SD --> Plan[Logical Planning]
    Plan --> Gen[SQL Generation]
    Gen --> Val[SQL Validation]
    Val --> Exec[Database Execution]
    Exec --> Cond{Success / Retries Left?}
    Cond -- "No / Limit Reached" --> Sum[Summarize Response]
    Cond -- "Yes (Failed < 3)" --> Inc[Increment Retry]
    Inc --> Val
    Sum --> End([Final Response])
```
* **Schema Discovery**: Dynamically scans system information schemas to fetch current active tables and columns.
* **Logical Planning**: Generates high-level logical designs before writing queries.
* **SQL Validation**: Automatically corrects code syntax and maps schemas against runtime database errors.
* **Intelligent Retry**: Executes up to 3 self-correction loops recursively using Gemini to resolve exceptions.
* **Summarizer**: Dynamically translates raw tables and records into beautiful, tailored human-readable answers.

---

## 📊 Evaluation & Benchmarking

The workspace contains an automated evaluation runner comparing both architectures over representative text-to-SQL tasks.

To execute the benchmark suite and see a side-by-side performance comparison:
```bash
python app/evaluate.py
```

### Sample Benchmarking Output:
```text
============================================================
           PIPELINE COMPARISON REPORT
============================================================

[Pipeline 1] Task 3: Prompt Chaining (OpenAI)
Question                                   Success Retry Time (ms) Error
How many customers are in the USA?             Yes    No   1245.34  None
List all product lines.                        Yes    No    980.20  None
What is the total quantity of products?        Yes   Yes   2150.12  None
...

[Pipeline 2] Task 4: Agentic Graph (Gemini)
Question                                   Success Retry Time (ms) Error
How many customers are in the USA?             Yes    No   1840.45  None
List all product lines.                        Yes    No   1420.30  None
What is the total quantity of products?        Yes    No   1550.15  None
...

============================================================
                     METRICS SUMMARY
============================================================
Prompt Chaining Success Rate : 100.00%
Agentic Graph Success Rate   : 100.00%
Prompt Chaining Avg Time     : 1458.55 ms
Agentic Graph Avg Time       : 1603.63 ms
============================================================
```

---

## 🔌 Unified API Endpoints

FastAPI provides standard HTTP endpoints. OpenAPI docs are available at `http://127.0.0.1:8002/docs`.

### 1. Health Check
* **Method**: `GET`
* **Path**: `/health`
* **Response**: `{"status": "ok"}`

### 2. Prompt Chaining Pipeline
* **Method**: `POST`
* **Path**: `/api/v1/chaining`
* **Request Body**:
  ```json
  {
    "question": "Show top 3 customers with the highest credit limit"
  }
  ```
* **Response Body**:
  ```json
  {
    "question": "Show top 3 customers with the highest credit limit",
    "sql": "SELECT customerName, creditLimit FROM customers ORDER BY creditLimit DESC LIMIT 3",
    "result": [
      { "customerName": "Euro+ Shopping Channel", "creditLimit": 227600.00 },
      { "customerName": "Mini Gifts Distributors Ltd.", "creditLimit": 210500.00 },
      { "customerName": "VIP Gifts & Toys", "creditLimit": 141300.00 }
    ],
    "status": "success",
    "retry_needed": false,
    "error": null
  }
  ```

### 3. Agentic Graph Pipeline
* **Method**: `POST`
* **Path**: `/api/v1/agentic` (or legacy compatibility alias `/agent/sql`)
* **Request Body**:
  ```json
  {
    "question": "Show top 3 customers with the highest credit limit"
  }
  ```
* **Response Body**:
  ```json
  {
    "sql": "SELECT customerName, creditLimit FROM customers ORDER BY creditLimit DESC LIMIT 3",
    "result": [
      { "customerName": "Euro+ Shopping Channel", "creditLimit": 227600.00 },
      { "customerName": "Mini Gifts Distributors Ltd.", "creditLimit": 210500.00 },
      { "customerName": "VIP Gifts & Toys", "creditLimit": 141300.00 }
    ],
    "summary": "The top three customers with the highest credit limits are Euro+ Shopping Channel ($227,600), Mini Gifts Distributors Ltd. ($210,500), and VIP Gifts & Toys ($141,300).",
    "status": "success",
    "retries": 0,
    "plan": "Planning logic used...",
    "trace": [
      "[Schema Discovery] Found tables: [...]",
      "[Planning] Identify table customers, order by creditLimit...",
      "[SQL Validation] validated=...",
      "[Summarize Output] synthesized response..."
    ],
    "error": null
  }
  ```

---

## 🔒 Security and Safeguards

To prevent SQL injection or accidental database corruption, all queries pass through a unified check in `app/core/security.py`:
* **Read-Only Enforcement**: Query string must begin with a `SELECT` or a `WITH` statement.
* **Blocked Operations**: Reject all destructive DDL/DML statements containing: `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `CREATE`, `GRANT`, `REVOKE`, or `COPY`.
* Non-conforming statements are blocked instantly with a `400` execution result.

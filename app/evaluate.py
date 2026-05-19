import sys
import time
from pathlib import Path

# Add project root to sys.path to prevent ModuleNotFoundError
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from app.pipelines.agentic.workflow import build_graph
from app.pipelines.prompt_chaining.executor import Executor
from app.prompts.templates import SCHEMA


def evaluate():
    dataset = [
        {"question": "How many customers are in the USA?", "expected_sql": "SELECT COUNT(*) FROM customers WHERE country = 'USA'"},
        {"question": "List all product lines.", "expected_sql": "SELECT * FROM productlines"},
        {"question": "What is the total quantity of products ordered?", "expected_sql": "SELECT SUM(quantityOrdered) FROM orderdetails"},
        {"question": "Show the list of offices and their corresponding cities.", "expected_sql": "SELECT officeCode, city FROM offices"},
        {"question": "Who does employee number 1002 report to?", "expected_sql": "SELECT reportsTo FROM employees WHERE employeeNumber = 1002"},
    ]

    print("=" * 60)
    print("           TEXT-TO-SQL PIPELINE EVALUATION SYSTEM")
    print("=" * 60)

    # Initialize both executors
    chaining_executor = Executor(SCHEMA)
    agentic_graph = build_graph()

    chaining_results = []
    agentic_results = []

    print("\n--- Evaluating: Task 3 Prompt Chaining (OpenAI) ---")
    for idx, item in enumerate(dataset):
        q = item["question"]
        print(f"[{idx+1}/{len(dataset)}] {q}")
        start = time.perf_counter()
        try:
            res = chaining_executor.run(q)
            elapsed = (time.perf_counter() - start) * 1000
            chaining_results.append({
                "Question": q,
                "Success": "Yes" if res.get("status") == "success" else "No",
                "Retry": "Yes" if res.get("retry_needed") else "No",
                "Time (ms)": elapsed,
                "Error": res.get("error") or "None"
            })
        except Exception as e:
            chaining_results.append({
                "Question": q,
                "Success": "No",
                "Retry": "No",
                "Time (ms)": 0.0,
                "Error": str(e)
            })

    print("\n--- Evaluating: Agentic Graph (Gemini) ---")
    for idx, item in enumerate(dataset):
        q = item["question"]
        print(f"[{idx+1}/{len(dataset)}] {q}")
        start = time.perf_counter()
        try:
            initial_state = {
                "question": q,
                "tables": [],
                "schema": "",
                "plan": "",
                "sql": "",
                "validated_sql": "",
                "execution": {},
                "summary": "",
                "retries": 0,
                "trace": [],
            }
            res = agentic_graph.invoke(initial_state)
            elapsed = (time.perf_counter() - start) * 1000

            exec_info = res.get("execution", {})
            success = "Yes" if exec_info.get("success") else "No"
            retry = "Yes" if res.get("retries", 0) > 0 else "No"

            agentic_results.append({
                "Question": q,
                "Success": success,
                "Retry": retry,
                "Time (ms)": elapsed,
                "Error": exec_info.get("error") or "None"
            })
        except Exception as e:
            agentic_results.append({
                "Question": q,
                "Success": "No",
                "Retry": "No",
                "Time (ms)": 0.0,
                "Error": str(e)
            })

    # Print results
    df_chain = pd.DataFrame(chaining_results)
    df_agent = pd.DataFrame(agentic_results)

    print("\n" + "=" * 60)
    print("           PIPELINE COMPARISON REPORT")
    print("=" * 60)

    print("\n[Pipeline 1]: Prompt Chaining (OpenAI)")
    print(df_chain.to_string(index=False))

    print("\n[Pipeline 2]: Agentic Graph (Gemini)")
    print(df_agent.to_string(index=False))

    # Calculate performance metrics
    chain_success_rate = (df_chain["Success"] == "Yes").mean() * 100
    agent_success_rate = (df_agent["Success"] == "Yes").mean() * 100

    chain_avg_time = df_chain["Time (ms)"].mean()
    agent_avg_time = df_agent["Time (ms)"].mean()

    print("\n" + "=" * 60)
    print("                     METRICS SUMMARY")
    print("=" * 60)
    print(f"Prompt Chaining Success Rate : {chain_success_rate:.2f}%")
    print(f"Agentic Graph Success Rate   : {agent_success_rate:.2f}%")
    print(f"Prompt Chaining Avg Time     : {chain_avg_time:.2f} ms")
    print(f"Agentic Graph Avg Time       : {agent_avg_time:.2f} ms")
    print("=" * 60)

if __name__ == "__main__":
    evaluate()

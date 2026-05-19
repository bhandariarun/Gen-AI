import json
import logging

from app.core.config import PROJECT_ROOT
from app.core.database import execute_query
from app.core.security import is_safe_sql
from app.pipelines.prompt_chaining.sql_generator import SQLGenerator

# Setup logging
LOGS_DIR = PROJECT_ROOT / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

query_logger = logging.getLogger("prompt_chaining_query_logger")
query_logger.setLevel(logging.INFO)
query_logger.handlers = []

handler = logging.FileHandler(LOGS_DIR / "query_logs.json")
handler.setFormatter(logging.Formatter('%(message)s'))
query_logger.addHandler(handler)

class Executor:
    def __init__(self, schema: str):
        self.generator = SQLGenerator(schema)
        self.schema = schema

    def run(self, question: str) -> dict:
        log_entry = {"question": question}

        try:
            # 1. Decompose natural language question
            decomposition = self.generator.decompose(question)
            log_entry["decomposition"] = decomposition

            # 2. Generate SELECT SQL
            sql = self.generator.generate_sql(decomposition)
            log_entry["generated_sql"] = sql

            # 3. Validate SQL safety rules
            if not is_safe_sql(sql):
                log_entry["status"] = "failed"
                log_entry["error"] = "Unsafe SQL blocked"
                query_logger.info(json.dumps(log_entry))
                return {
                    "question": question,
                    "sql": sql,
                    "result": [],
                    "status": "failed",
                    "error": "Unsafe SQL blocked"
                }

            # 4. Execute SQL query
            result, error = execute_query(sql)

            # 5. Retry if failed (Self-Correction Loop)
            retry_needed = False
            if error:
                retry_needed = True
                log_entry["first_attempt_error"] = error
                sql = self.generator.fix_sql(sql, error)
                log_entry["fixed_sql"] = sql

                if is_safe_sql(sql):
                    result, error = execute_query(sql)
                else:
                    error = "Unsafe fixed SQL blocked"
                    result = None

            log_entry["result"] = result
            log_entry["error"] = error
            log_entry["status"] = "success" if result is not None else "failed"
            log_entry["retry_needed"] = retry_needed

            query_logger.info(json.dumps(log_entry))

            return {
                "question": question,
                "sql": sql,
                "result": result if result is not None else [],
                "status": log_entry["status"],
                "retry_needed": retry_needed,
                "error": error
            }
        except Exception as exc:
            log_entry["status"] = "failed"
            log_entry["error"] = str(exc)
            query_logger.info(json.dumps(log_entry))
            return {
                "question": question,
                "sql": "",
                "result": [],
                "status": "failed",
                "error": str(exc)
            }

import logging

from app.core.database import execute_sql_json

log = logging.getLogger(__name__)

def execution(state: dict) -> dict:
    trace = list(state.get("trace", []))
    sql = state.get("validated_sql", "")

    query_result = execute_sql_json(sql)
    exec_info: dict = {
        "success": query_result.success,
        "result": query_result.rows,
        "error": query_result.error if not query_result.success else None,
        "execution_time_ms": round(query_result.execution_time_ms, 2),
    }

    trace.append(
        f"[Execution] success={exec_info['success']} "
        f"time_ms={exec_info['execution_time_ms']}"
    )
    log.info(
        "execution success=%s time_ms=%.2f error=%s",
        exec_info["success"],
        exec_info["execution_time_ms"],
        exec_info.get("error", ""),
    )

    return {**state, "execution": exec_info, "trace": trace}

def increment_retry(state: dict) -> dict:
    new_retries = state.get("retries", 0) + 1
    log.info("increment_retry retries=%d", new_retries)
    return {
        **state,
        "sql": state.get("validated_sql", ""),
        "retries": new_retries,
    }

import logging
import re

from app.core.config import PROJECT_ROOT
from app.core.security import is_safe_sql
from app.pipelines.agentic.agents.llm import get_llm

log = logging.getLogger(__name__)
_PROMPTS_DIR = PROJECT_ROOT / "app" / "prompts"

def _load_prompt(filename: str) -> str:
    return (_PROMPTS_DIR / filename).read_text(encoding="utf-8")

def _clean_sql(raw: str) -> str:
    cleaned = re.sub(r"^```(?:sql)?\s*", "", raw.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip())
    return cleaned.strip()

def sql_validation(state: dict) -> dict:
    trace = list(state.get("trace", []))
    prompt_template = _load_prompt("sql_validator.txt")

    error = state.get("execution", {}).get("error") or ""
    error_section = f"\nExecution Error from previous attempt:\n{error}\n" if error else ""

    prompt = prompt_template.format(
        schema=state.get("schema", ""),
        sql=state.get("sql", ""),
        error_section=error_section,
    )

    raw_validated = get_llm().invoke(prompt).content
    validated_sql = _clean_sql(raw_validated)

    if not is_safe_sql(validated_sql):
        log.warning("sql_validation blocked unsafe SQL: %s", validated_sql[:200])
        validated_sql = "-- BLOCKED: generated SQL was not a safe SELECT query"

    trace.append(f"[SQL Validation] retries={state.get('retries', 0)} validated={validated_sql[:200]}")
    log.info("sql_validation validated_sql=%s", validated_sql.replace("\n", " ")[:200])

    return {**state, "validated_sql": validated_sql, "trace": trace}

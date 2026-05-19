import logging
import re

from app.core.config import PROJECT_ROOT
from app.pipelines.agentic.agents.llm import get_llm

log = logging.getLogger(__name__)
_PROMPTS_DIR = PROJECT_ROOT / "app" / "prompts"

def _load_prompt(filename: str) -> str:
    return (_PROMPTS_DIR / filename).read_text(encoding="utf-8")

def _clean_sql(raw: str) -> str:
    cleaned = re.sub(r"^```(?:sql)?\s*", "", raw.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip())
    return cleaned.strip()

def sql_generation(state: dict) -> dict:
    trace = list(state.get("trace", []))
    prompt_template = _load_prompt("sql_generator.txt")
    prompt = prompt_template.format(
        schema=state.get("schema", ""),
        question=state["question"],
        plan=state.get("plan", ""),
    )

    raw_sql = get_llm().invoke(prompt).content
    sql = _clean_sql(raw_sql)

    trace.append(f"[SQL Generation] {sql[:300]}")
    log.info("sql_generation sql=%s", sql.replace("\n", " ")[:200])

    return {**state, "sql": sql, "trace": trace}

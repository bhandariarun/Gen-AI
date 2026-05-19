import logging

from app.core.config import PROJECT_ROOT
from app.core.database import get_schema, list_tables
from app.pipelines.agentic.agents.llm import get_llm

log = logging.getLogger(__name__)
_PROMPTS_DIR = PROJECT_ROOT / "app" / "prompts"

def _load_prompt(filename: str) -> str:
    return (_PROMPTS_DIR / filename).read_text(encoding="utf-8")

def schema_discovery(state: dict) -> dict:
    trace = list(state.get("trace", []))
    tables = list_tables()
    schema = get_schema(tables)
    trace.append(f"[Schema Discovery] Found tables: {tables}")
    log.info("schema_discovery tables=%s", tables)
    return {**state, "tables": tables, "schema": schema, "trace": trace}

def planning(state: dict) -> dict:
    trace = list(state.get("trace", []))
    prompt_template = _load_prompt("planner.txt")
    prompt = prompt_template.format(
        tables=", ".join(state.get("tables", [])),
        question=state["question"],
    )

    plan = get_llm().invoke(prompt).content
    trace.append(f"[Planning] {plan[:300]}")
    log.info("planning question=%s plan_len=%d", state["question"], len(plan))

    return {**state, "plan": plan, "trace": trace}

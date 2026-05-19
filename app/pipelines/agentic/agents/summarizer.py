import logging

from app.core.config import PROJECT_ROOT
from app.pipelines.agentic.agents.llm import get_llm

log = logging.getLogger(__name__)
_PROMPTS_DIR = PROJECT_ROOT / "app" / "prompts"

def _load_prompt(filename: str) -> str:
    return (_PROMPTS_DIR / filename).read_text(encoding="utf-8")

def summarize_output(state: dict) -> dict:
    trace = list(state.get("trace", []))
    exec_info = state.get("execution", {})

    if not exec_info.get("success"):
        summary = (
            f"I was unable to answer '{state['question']}' after "
            f"{state.get('retries', 0)} attempt(s). "
            f"Last error: {exec_info.get('error', 'unknown error')}"
        )
        trace.append(f"[Summary] Failed after {state.get('retries', 0)} retries.")
        return {**state, "summary": summary, "trace": trace}

    prompt_template = _load_prompt("summarizer.txt")
    result = exec_info.get("result", [])
    prompt = prompt_template.format(
        question=state["question"],
        sql=state.get("validated_sql", ""),
        result=result,
    )

    summary = get_llm().invoke(prompt).content
    trace.append(f"[Summary] {summary[:200]}")
    log.info("summarize_output summary=%s", summary[:200])

    return {**state, "summary": summary, "trace": trace}

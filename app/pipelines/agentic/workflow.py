from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph


class AgentState(TypedDict):
    question: str
    tables: list[str]
    schema: str
    plan: str
    sql: str
    validated_sql: str
    execution: dict
    summary: str
    retries: int
    trace: list[str]

MAX_RETRIES = 3

def should_retry(state: AgentState) -> str:
    execution_failed = not state.get("execution", {}).get("success", False)
    retries_remaining = state.get("retries", 0) < MAX_RETRIES
    if execution_failed and retries_remaining:
        return "retry"
    return "done"

def build_graph():
    from app.pipelines.agentic.agents.executor import execution, increment_retry
    from app.pipelines.agentic.agents.planner import planning, schema_discovery
    from app.pipelines.agentic.agents.sql_generator import sql_generation
    from app.pipelines.agentic.agents.summarizer import summarize_output
    from app.pipelines.agentic.agents.validator import sql_validation

    g = StateGraph(AgentState)

    g.add_node("schema_discovery", schema_discovery)
    g.add_node("planning", planning)
    g.add_node("sql_generation", sql_generation)
    g.add_node("sql_validation", sql_validation)
    g.add_node("execution", execution)
    g.add_node("increment_retry", increment_retry)
    g.add_node("summarize_output", summarize_output)

    g.set_entry_point("schema_discovery")

    g.add_edge("schema_discovery", "planning")
    g.add_edge("planning", "sql_generation")
    g.add_edge("sql_generation", "sql_validation")
    g.add_edge("sql_validation", "execution")

    g.add_conditional_edges(
        "execution",
        should_retry,
        {
            "retry": "increment_retry",
            "done": "summarize_output",
        },
    )

    g.add_edge("increment_retry", "sql_validation")
    g.add_edge("summarize_output", END)

    return g.compile()

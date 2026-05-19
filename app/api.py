import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.core.config import load_dotenv
from app.pipelines.agentic.workflow import build_graph
from app.pipelines.prompt_chaining.executor import Executor
from app.prompts.templates import SCHEMA

# Ensure config is loaded
load_dotenv()

log = logging.getLogger(__name__)

app = FastAPI(
    title="Unified Text-to-SQL API Service",
    version="3.0.0",
    description="Unified backend exposing prompt-chaining and agentic workflows.",
)

# Initialize lazy pipelines
_chaining_executor = Executor(SCHEMA)
_agentic_graph = build_graph()

class SQLRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Natural-language question about the database")

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.post("/api/v1/chaining")
def run_prompt_chaining(request: SQLRequest) -> dict[str, object]:
    """Execute Task 3: Prompt Chaining workflow (OpenAI gpt-4o-mini)."""
    log.info("API Chaining Query: %s", request.question)
    try:
        result = _chaining_executor.run(request.question)
        return result
    except Exception as exc:
        log.exception("Prompt chaining execution failed")
        raise HTTPException(status_code=500, detail=f"Chaining pipeline failed: {str(exc)}") from exc

@app.post("/api/v1/agentic")
def run_agentic(request: SQLRequest) -> dict[str, object]:
    """Execute Self-Correcting Agentic workflow (Google Gemini)."""
    log.info("API Agentic Query: %s", request.question)
    initial_state = {
        "question": request.question,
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

    try:
        result = _agentic_graph.invoke(initial_state)
    except Exception as exc:
        log.exception("Graph execution failed")
        raise HTTPException(status_code=500, detail=f"Agentic pipeline failed: {str(exc)}") from exc

    exec_info = result.get("execution", {})
    status = "success" if exec_info.get("success") else "failed"

    log.info(
        "Agentic execution question=%s status=%s retries=%d",
        request.question,
        status,
        result.get("retries", 0),
    )

    return {
        "sql": result.get("validated_sql") or result.get("sql"),
        "result": exec_info.get("result"),
        "summary": result.get("summary", ""),
        "status": status,
        "retries": result.get("retries", 0),
        "plan": result.get("plan", ""),
        "trace": result.get("trace", []),
        "error": exec_info.get("error"),
    }

# Keep original task4 alias for backward compatibility
@app.post("/agent/sql")
def run_sql_agent_alias(request: SQLRequest) -> dict[str, object]:
    """Alias for /api/v1/agentic to preserve compatibility with existing tools."""
    return run_agentic(request)

import time
from dataclasses import dataclass

import psycopg2
from psycopg2.extras import RealDictCursor

from app.core.config import get_database_url


@dataclass(frozen=True)
class QueryResult:
    success: bool
    output: str
    error: str
    execution_time_ms: float

@dataclass(frozen=True)
class JsonQueryResult:
    success: bool
    rows: list[dict[str, object]]
    error: str
    execution_time_ms: float

def get_connection():
    return psycopg2.connect(get_database_url())

def execute_query(sql: str) -> tuple[list[dict] | None, str | None]:
    """Execute raw SQL query using psycopg2 and return rows as list of dicts."""
    try:
        conn = get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql)
                if cur.description:
                    results = [dict(row) for row in cur.fetchall()]
                    return results, None
                else:
                    conn.commit()
                    return [], None
        finally:
            conn.close()
    except Exception as e:
        return None, str(e)

def execute_sql_json(sql: str) -> JsonQueryResult:
    """Executes SQL and returns JsonQueryResult."""
    started = time.perf_counter()
    normalized = sql.strip().rstrip(";")
    if not normalized:
        return JsonQueryResult(success=True, rows=[], error="", execution_time_ms=0.0)

    rows, error = execute_query(normalized)
    elapsed_ms = (time.perf_counter() - started) * 1000

    if error:
        return JsonQueryResult(
            success=False,
            rows=[],
            error=error,
            execution_time_ms=elapsed_ms,
        )

    return JsonQueryResult(
        success=True,
        rows=rows if rows is not None else [],
        error="",
        execution_time_ms=elapsed_ms,
    )

def list_tables() -> list[str]:
    """Get list of all public table names in the database."""
    sql = (
        "SELECT table_name "
        "FROM information_schema.tables "
        "WHERE table_schema = 'public' AND table_type = 'BASE TABLE' "
        "ORDER BY table_name;"
    )
    rows, error = execute_query(sql)
    if error or not rows:
        return []
    return [row["table_name"] for row in rows]

def get_schema(tables: list[str]) -> str:
    """Retrieve string representation of database schema for specified tables."""
    if not tables:
        return ""

    parts: list[str] = []
    for table in tables:
        sql = (
            "SELECT column_name, data_type, is_nullable "
            "FROM information_schema.columns "
            f"WHERE table_schema = 'public' AND table_name = '{table}' "
            "ORDER BY ordinal_position;"
        )
        rows, error = execute_query(sql)
        if error or not rows:
            continue

        parts.append(f"Table: {table}")
        for row in rows:
            col_name = row["column_name"].strip()
            data_type = row["data_type"].strip()
            nullable = "nullable" if row["is_nullable"] == "YES" else "not null"
            parts.append(f'  - "{col_name}" ({data_type}, {nullable})')

    return "\n".join(parts)

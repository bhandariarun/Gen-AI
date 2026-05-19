import re

BLOCKED_SQL_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|GRANT|REVOKE|COPY)\b",
    re.IGNORECASE,
)

def is_safe_sql(sql: str) -> bool:
    """
    Ensure the SQL query is a safe SELECT or WITH statement and doesn't contain destructive commands.
    Provides unified validation for both Prompt Chaining and Agentic pipelines.
    """
    if not sql:
        return False

    normalized = sql.strip().rstrip(";").strip()
    if not normalized:
        return False

    # Must start with SELECT or WITH
    if not normalized.upper().startswith(("SELECT", "WITH")):
        return False

    # Must not contain any destructive/administrative SQL commands
    if BLOCKED_SQL_RE.search(normalized):
        return False

    return True

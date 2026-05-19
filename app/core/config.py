import logging
import os
from pathlib import Path

log = logging.getLogger(__name__)

# Root is two levels up from app/core/config.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"

def load_dotenv(path: Path = ENV_FILE) -> None:
    if not path.exists():
        log.warning(".env file not found at %s", path)
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

def get_database_url() -> str:
    load_dotenv()
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        return db_url

    # Construct from components
    user = os.environ.get("POSTGRES_USER", "postgres")
    password = os.environ.get("POSTGRES_PASSWORD", "postgres")
    host = os.environ.get("POSTGRES_HOST", "localhost")
    port = os.environ.get("POSTGRES_PORT", "5438")
    db = os.environ.get("POSTGRES_DB", "classicmodels")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"

def postgres_env() -> dict[str, str]:
    load_dotenv()
    required = [
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
    ]
    missing = [key for key in required if not os.environ.get(key)]
    if missing:
        raise RuntimeError(f"Missing required database settings: {', '.join(missing)}")

    env = os.environ.copy()
    env["PGPASSWORD"] = os.environ["POSTGRES_PASSWORD"]
    return env

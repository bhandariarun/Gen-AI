import json
import os

from openai import OpenAI

from app.core.config import load_dotenv

load_dotenv()

_client = None

def get_openai_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your-openai-api-key-here":
            raise RuntimeError(
                "OPENAI_API_KEY is not set or contains the default placeholder value in .env. "
                "Please configure a valid OPENAI_API_KEY."
            )
        _client = OpenAI(api_key=api_key)
    return _client

class SQLGenerator:
    def __init__(self, schema: str):
        self.schema = schema

    def decompose(self, question: str) -> dict:
        prompt = f"""
        Given the following database schema:
        {self.schema}

        Decompose the natural language question into a structured JSON object containing:
        - Intent
        - Tables
        - Columns
        - Filters
        - Joins

        Question: {question}
        """
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)

    def generate_sql(self, decomposition: dict) -> str:
        prompt = f"""
        Given the following database schema:
        {self.schema}

        And the structured decomposition:
        {json.dumps(decomposition)}

        Generate a PostgreSQL SELECT query. Return ONLY the raw SQL.
        """
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip().replace("```sql", "").replace("```", "")

    def fix_sql(self, sql: str, error: str) -> str:
        prompt = f"""
        The following SQL query failed with an error:
        SQL: {sql}
        Error: {error}

        Given the database schema:
        {self.schema}

        Fix the SQL query. Return ONLY the raw fixed SQL.
        """
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip().replace("```sql", "").replace("```", "")

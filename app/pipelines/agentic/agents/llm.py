import logging
import os

from app.core.config import load_dotenv

load_dotenv()

_llm = None  # lazy singleton
log = logging.getLogger(__name__)

def get_llm():
    """Return a cached ChatGoogleGenerativeAI instance."""
    global _llm
    if _llm is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. "
                "Add GEMINI_API_KEY=<your-key> to your .env file.\n"
                "Get a free key at: https://aistudio.google.com/app/apikey"
            )
        from langchain_google_genai import ChatGoogleGenerativeAI
        _llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.0,
        )
        log.info("LLM initialised: gemini-2.5-flash")
    return _llm

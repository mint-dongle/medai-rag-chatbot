"""Groq LLM loading.

Returns ``None`` (instead of raising) when no API key is configured, so the
web layer can show a graceful error instead of crashing.
"""

import os

from app.common.logger import get_logger
from app.config.config import GROQ_API_KEY, GROQ_MODEL

logger = get_logger(__name__)


def load_llm(model_name=None, groq_api_key=None):
    """Create a ChatGroq client, or return None if no key is configured."""
    api_key = (groq_api_key if groq_api_key is not None else os.getenv("GROQ_API_KEY", GROQ_API_KEY) or "").strip()
    if not api_key:
        logger.warning("GROQ_API_KEY is not set; LLM unavailable.")
        return None

    model = (model_name or os.getenv("GROQ_MODEL", GROQ_MODEL) or "").strip()
    if not model:
        model = "llama-3.1-8b-instant"

    try:
        from langchain_groq import ChatGroq

        logger.info("Loading LLM from Groq (model=%s)...", model)
        llm = ChatGroq(
            api_key=api_key,
            model=model,
            temperature=0.7,
            max_tokens=500,
        )
        logger.info("LLM loaded successfully from Groq.")
        return llm
    except Exception:
        logger.exception("Failed to load LLM model.")
        return None

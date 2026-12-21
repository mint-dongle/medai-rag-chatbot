"""FAISS vector store load/save. The index is a regenerable local artifact."""

import os

from app.common.logger import get_logger
from app.config.config import DB_FAISS_PATH

logger = get_logger(__name__)


def _index_exists(path):
    return os.path.exists(os.path.join(path, "index.faiss"))


def load_vector_store():
    """Load the local FAISS index, or return None if it has not been built."""
    if not _index_exists(DB_FAISS_PATH):
        logger.warning(
            "No FAISS index found at %s. Build it with: python -m app.components.data_loader",
            DB_FAISS_PATH,
        )
        return None
    try:
        from langchain_community.vectorstores import FAISS

        from app.components.embeddings import get_embedding_model

        logger.info("Loading existing vector store...")
        return FAISS.load_local(
            DB_FAISS_PATH,
            get_embedding_model(),
            allow_dangerous_deserialization=True,  # only load indexes you built yourself
        )
    except Exception:
        logger.exception("Failed to load existing vector store.")
        return None


def save_vector_store(text_chunks):
    if not text_chunks:
        raise ValueError("No chunks were found.")
    from langchain_community.vectorstores import FAISS

    from app.components.embeddings import get_embedding_model

    logger.info("Generating your new vector store...")
    db = FAISS.from_documents(text_chunks, get_embedding_model())
    os.makedirs(DB_FAISS_PATH, exist_ok=True)
    db.save_local(DB_FAISS_PATH)
    logger.info("Vector store saved successfully...")
    return db

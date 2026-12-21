from app.common.logger import get_logger
from app.config.config import EMBEDDING_MODEL

logger = get_logger(__name__)


def get_embedding_model():
    from langchain_huggingface import HuggingFaceEmbeddings

    logger.info("Initialising embedding model %s...", EMBEDDING_MODEL)
    model = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    logger.info("Embedding model loaded successfully.")
    return model

"""Load PDFs from DATA_PATH and split them into chunks."""

import os

from app.common.logger import get_logger
from app.config.config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_PATH

logger = get_logger(__name__)


def load_pdf_files():
    if not os.path.isdir(DATA_PATH):
        logger.warning("Data path does not exist: %s", DATA_PATH)
        return []
    try:
        from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader

        logger.info("Loading files from %s", DATA_PATH)
        loader = DirectoryLoader(DATA_PATH, glob="*.pdf", loader_cls=PyPDFLoader)
        documents = loader.load()
        logger.info("Fetched %d document pages.", len(documents))
        return documents
    except Exception:
        logger.exception("Failed to load PDFs")
        return []


def create_text_chunks(documents):
    if not documents:
        logger.warning("No documents were found to chunk.")
        return []
    try:
        try:
            from langchain_text_splitters import RecursiveCharacterTextSplitter
        except ImportError:  # older LangChain layout
            from langchain.text_splitter import RecursiveCharacterTextSplitter

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
        )
        text_chunks = text_splitter.split_documents(documents)
        logger.info("Generated %d text chunks.", len(text_chunks))
        return text_chunks
    except Exception:
        logger.exception("Failed to generate text chunks.")
        return []

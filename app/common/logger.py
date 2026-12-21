import logging
import os
from datetime import datetime

_configured = False


def get_logger(name):
    global _configured
    if not _configured:
        handlers = [logging.StreamHandler()]
        log_dir = os.getenv("LOG_DIR", "Running_logs")
        try:
            os.makedirs(log_dir, exist_ok=True)
            handlers.append(
                logging.FileHandler(
                    os.path.join(log_dir, f"log_{datetime.now():%Y-%m-%d}.log")
                )
            )
        except OSError:
            pass
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
            handlers=handlers,
        )
        _configured = True
    return logging.getLogger(name)

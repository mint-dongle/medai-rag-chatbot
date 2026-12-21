import os
import sys
import tempfile

# Use a throwaway history DB and no real API key for every test run.
os.environ["CHAT_HISTORY_DB"] = os.path.join(tempfile.mkdtemp(), "test_history.db")
os.environ.pop("GROQ_API_KEY", None)
os.environ.setdefault("LOG_DIR", tempfile.mkdtemp())
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

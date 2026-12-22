# MedAI — Medical RAG Chatbot

MedAI is a medical question-answering chatbot that uses retrieval-augmented
generation (RAG): it retrieves relevant passages from local medical PDFs with
FAISS, optionally adds DuckDuckGo web results for current information, and
streams an answer from a Groq-hosted LLM into a Flask chat UI with saved
conversation history.

> **Educational demo only.** MedAI provides informational assistance and does
> not replace professional medical advice, diagnosis, or treatment. Always
> consult a qualified healthcare professional, and seek immediate emergency
> care in an emergency.

## Screenshots

![MedAI chat interface on desktop, showing the conversation sidebar and a demo conversation about vitamin D deficiency with a sources note and medical disclaimer](docs/screenshots/medai-chat.svg)

*Desktop view with an illustrative demo conversation (seeded sample content, not a live model response).*

<p align="center">
  <img src="docs/screenshots/medai-mobile.svg" alt="MedAI chat interface at mobile width, showing the same demo conversation" width="320">
</p>

*Mobile-width view of the same demo conversation.*

## Architecture

```
User question
    │
    ▼
Flask app (app/application.py) ── streaming SSE responses to templates/index.html
    │
    ├─► FAISS vector store (local medical PDFs, MiniLM embeddings)
    ├─► DuckDuckGo web search (only when local context is weak / question is current)
    └─► Groq LLM (LangChain) with a custom medical-assistant prompt
    │
    ▼
SQLite conversation history (instance/chat_history.db)
```

- **Retrieval:** PDFs in `data/` are chunked (450 chars, 50 overlap), embedded
  with `sentence-transformers/all-MiniLM-L6-v2`, and indexed in FAISS.
- **Generation:** LangChain + Groq (`llama-3.1-8b-instant` by default,
  configurable), streamed token-by-token over Server-Sent Events.
- **History:** conversations and messages are stored in SQLite and shown in
  the sidebar; chats can be reopened, deleted, or cleared.

## Setup

Requires Python 3.10+.

```bash
git clone https://github.com/mint-dongle/medai-rag-chatbot.git
cd medai-rag-chatbot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then fill in your own keys
```

Environment variables (see `.env.example`):

| Variable | Required | Purpose |
|---|---|---|
| `GROQ_API_KEY` | Yes | Groq API key for the LLM |
| `GROQ_MODEL` | No | Groq model name (default `llama-3.1-8b-instant`) |
| `FLASK_SECRET_KEY` | No | Flask session secret (random if unset) |
| `DATA_PATH` | No | Folder of source PDFs (default `data/`) |
| `DB_FAISS_PATH` | No | FAISS index folder (default `vectorstore/db_faiss`) |
| `CHAT_HISTORY_DB` | No | SQLite history file (default `instance/chat_history.db`) |

Never commit your real `.env` — it is gitignored.

## Build the knowledge base

Place medical PDFs you have the right to use in `data/`, then build the index:

```bash
python -m app.components.data_loader
```

This creates the FAISS index under `vectorstore/db_faiss/` (gitignored, since
it is a regenerable artifact). Without an index, the app still runs and falls
back to web search.

## Run

```bash
python run.py
```

Then open http://127.0.0.1:5000 in your browser.

## Tests

```bash
pip install pytest
python -m pytest tests/ -q
```

Tests use a mocked LLM and a temporary database, so no API key is needed.

## Project structure

```
app/
  application.py        Flask routes, streaming /chat endpoint
  components/
    retriever.py        Prompt, local retrieval, web-search decision
    llm.py              Groq LLM loading
    vector_store.py     FAISS load/save
    embeddings.py       Hugging Face embedding model
    pdf_load.py         PDF loading and chunking
    data_loader.py      Build-the-index entry point
    web_search.py       DuckDuckGo search
    history.py          SQLite conversation history
  config/config.py      Environment-based configuration
templates/index.html    Chat UI
tests/                  Mocked-LLM and no-key tests
```

## Limitations

- Answers depend on the quality and coverage of the PDFs you index and on the
  LLM; they can be incomplete or wrong. This is not a medical device and must
  not be used for diagnosis or treatment decisions.
- Web search results are only as reliable as their sources.
- Chat history is stored locally in SQLite without user accounts or
  authentication, so run it locally or add auth before deploying publicly.
- No evaluation metrics are claimed yet; answer quality has not been formally
  benchmarked.

## Guided workflow

Prefer a guided workflow? The method behind MedAI — PDF ingestion, FAISS
retrieval, a streaming Flask chat UI, saved history and mocked-LLM tests — is
available as an agent skill on Agensi:
[Build a RAG Chatbot Over Your PDFs — LangChain & FAISS](https://www.agensi.io/skills/build-a-rag-chatbot-over-your-pdfs-langchain-faiss)

## Author

Built by Souvik Swayang Prakash as an AI/ML portfolio project.

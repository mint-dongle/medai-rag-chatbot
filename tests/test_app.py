"""Route, streaming and no-key tests with a mocked LLM (no API key needed)."""

import json

import pytest

from app import application
from app.components import history


@pytest.fixture()
def client():
    application.app.config.update(TESTING=True)
    history.create_table()
    history.clear_history()
    with application.app.test_client() as c:
        yield c


class FakeChunk:
    def __init__(self, content):
        self.content = content


class FakeLLM:
    def stream(self, prompt):
        yield FakeChunk("Hello ")
        yield FakeChunk("from MedAI.")

    def invoke(self, prompt):
        return FakeChunk("Hello from MedAI.")


def parse_sse(body):
    events = []
    for block in body.strip().split("\n\n"):
        event, data = None, None
        for line in block.splitlines():
            if line.startswith("event:"):
                event = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                data = json.loads(line.split(":", 1)[1].strip())
        if event:
            events.append((event, data))
    return events


def test_index_renders_with_template(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"MedAI" in resp.data


def test_chat_streams_tokens_and_done_once(client, monkeypatch):
    monkeypatch.setattr(application, "retrieve_local_documents", lambda q: [])
    monkeypatch.setattr(application, "need_web_search", lambda q, d: False)
    monkeypatch.setattr(application, "load_llm", lambda: FakeLLM())

    resp = client.post("/chat", json={"prompt": "What is fever?", "conversation_id": ""})
    assert resp.status_code == 200
    events = parse_sse(resp.get_data(as_text=True))
    kinds = [e for e, _ in events]
    assert kinds.count("token") == 2
    assert kinds.count("done") == 1
    done = dict(events)["done"]
    assert done["answer"] == "Hello from MedAI."
    assert done["is_new"] is True
    assert done["conversation_id"]

    # Assistant answer saved exactly once.
    messages = history.get_messages(done["conversation_id"])
    assert [m["role"] for m in messages] == ["user", "assistant"]

    # Follow-up in the same conversation is not new.
    resp2 = client.post(
        "/chat",
        json={"prompt": "And cough?", "conversation_id": str(done["conversation_id"])},
    )
    done2 = dict(parse_sse(resp2.get_data(as_text=True)))["done"]
    assert done2["conversation_id"] == done["conversation_id"]
    assert done2["is_new"] is False


def test_chat_without_api_key_fails_gracefully(client, monkeypatch):
    monkeypatch.setattr(application, "retrieve_local_documents", lambda q: [])
    monkeypatch.setattr(application, "need_web_search", lambda q, d: False)
    monkeypatch.setattr(application, "load_llm", lambda: None)

    resp = client.post("/chat", json={"prompt": "What is fever?", "conversation_id": ""})
    assert resp.status_code == 200
    events = parse_sse(resp.get_data(as_text=True))
    kinds = [e for e, _ in events]
    assert "error" in kinds
    assert "done" not in kinds


def test_chat_rejects_empty_question(client):
    resp = client.post("/chat", json={"prompt": "  ", "conversation_id": ""})
    assert resp.status_code == 400


def test_new_delete_clear_routes(client):
    cid = history.create_conversation("Test chat")
    history.save_message(cid, "user", "hi")
    assert history.conversation_exists(cid)

    assert client.get("/new").status_code == 302
    assert client.get(f"/delete/{cid}").status_code == 302
    assert not history.conversation_exists(cid)

    cid2 = history.create_conversation("Another")
    assert client.get("/clear").status_code == 302
    assert not history.conversation_exists(cid2)


def test_load_llm_without_key_returns_none(monkeypatch):
    from app.components.llm import load_llm

    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    assert load_llm(groq_api_key="") is None

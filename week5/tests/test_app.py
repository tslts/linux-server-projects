import json
import os

os.environ.setdefault("FLASK_SECRET_KEY", "pytest-only-secret")
os.environ.setdefault("COOKIE_SECURE", "0")

import app as chat_app


def setup_function():
    chat_app.app.config.update(
        TESTING=True,
        SECRET_KEY="pytest-only-secret",
        SESSION_COOKIE_SECURE=False,
    )


def test_health_returns_ok():
    response = chat_app.app.test_client().get("/viikko5/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_health_returns_deployed_commit_sha(monkeypatch):
    monkeypatch.setenv("COMMIT_SHA", "a1b2c3d4e5f6")

    response = chat_app.app.test_client().get("/viikko5/health")

    assert response.status_code == 200
    assert response.json["commit"] == "a1b2c3d4e5f6"


def test_index_page_loads():
    response = chat_app.app.test_client().get("/viikko5/")

    assert response.status_code == 200
    assert b"/viikko5/static/app.js" in response.data


def test_history_is_empty_without_conversation():
    response = chat_app.app.test_client().get("/viikko5/api/history")

    assert response.status_code == 200
    assert response.json == {"messages": []}


def test_new_conversation_clears_session():
    client = chat_app.app.test_client()

    with client.session_transaction() as session:
        session["conversation_id"] = 123

    response = client.post("/viikko5/api/new")

    assert response.status_code == 200
    assert response.json == {"ok": True}

    with client.session_transaction() as session:
        assert "conversation_id" not in session


def test_chat_rejects_empty_message():
    response = chat_app.app.test_client().post(
        "/viikko5/api/chat",
        json={"message": "   "},
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_chat_rejects_oversized_message():
    response = chat_app.app.test_client().post(
        "/viikko5/api/chat",
        json={"message": "x" * 8001},
    )

    assert response.status_code == 413
    assert "error" in response.json


def test_chat_streams_mocked_model_response(monkeypatch):
    saved_messages = []

    monkeypatch.setattr(chat_app.db, "create_conversation", lambda: 42)
    monkeypatch.setattr(
        chat_app.db,
        "add_message",
        lambda conversation_id, role, content: saved_messages.append(
            (conversation_id, role, content)
        ),
    )

    class MockModelResponse:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def raise_for_status(self):
            return None

        def iter_lines(self, decode_unicode=True):
            yield json.dumps({"response": "Hello "})
            yield json.dumps({"response": "there!"})
            yield json.dumps({"done": True})

    monkeypatch.setattr(
        chat_app.requests,
        "post",
        lambda *args, **kwargs: MockModelResponse(),
    )

    response = chat_app.app.test_client().post(
        "/viikko5/api/chat",
        json={"message": "Say hello"},
    )

    chunks = [
        json.loads(line)
        for line in response.get_data(as_text=True).splitlines()
    ]

    assert response.status_code == 200
    assert {"token": "Hello "} in chunks
    assert {"token": "there!"} in chunks
    assert {"done": True} in chunks
    assert saved_messages == [
        (42, "user", "Say hello"),
        (42, "assistant", "Hello there!"),
    ]

import os

os.environ.setdefault("FLASK_SECRET_KEY", "pytest-only-secret")
os.environ.setdefault("COOKIE_SECURE", "0")

#import flask app for testing
import app as chat_app


def setup_function():
    # configure the app for testing
    # http connection used so secure is not necessary
    chat_app.app.config.update(
        TESTING=True,
        SECRET_KEY="pytest-only-secret",
        SESSION_COOKIE_SECURE=False,
    )


def test_health_returns_ok():
    client = chat_app.app.test_client()

    response = client.get("/viikko5/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_index_page_loads():
    client = chat_app.app.test_client()

    response = client.get("/viikko5/")

    assert response.status_code == 200
    assert b"/viikko5/static/app.js" in response.data


def test_history_is_empty_without_conversation():
    #new sessions does not have conversation
    # history returns empty message list
    client = chat_app.app.test_client()

    response = client.get("/viikko5/api/history")

    assert response.status_code == 200
    assert response.json == {"messages": []}


def test_new_conversation_clears_session():
    # simulation for existing conversation
    client = chat_app.app.test_client()

    with client.session_transaction() as session:
        session["conversation_id"] = 123

    response = client.post("/viikko5/api/new")

    assert response.status_code == 200
    assert response.json == {"ok": True}

    with client.session_transaction() as session:
        assert "conversation_id" not in session


def test_chat_rejects_empty_message():
    client = chat_app.app.test_client()

    response = client.post(
        "/viikko5/api/chat",
        json={"message": "   "},
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_chat_rejects_oversized_message():
    client = chat_app.app.test_client()

    response = client.post(
        "/viikko5/api/chat",
        json={"message": "x" * 8001},
    )

    assert response.status_code == 413
    assert "error" in response.json

import json
import os
import re

import requests
from flask import (
    Flask,
    Response,
    jsonify,
    render_template,
    request,
    session,
    stream_with_context,
)

import db

BASE_PATH = "/viikko5"
OLLAMA_URL = os.environ.get(
    "OLLAMA_URL", "http://127.0.0.1:11434"
).rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:1b")

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path=f"{BASE_PATH}/static",
)
app.secret_key = os.environ["FLASK_SECRET_KEY"]
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "1") == "1",
)


def commit_sha():
    value = os.environ.get("COMMIT_SHA", "unknown")
    if re.fullmatch(r"[0-9a-fA-F]{7,64}", value):
        return value
    return "unknown"


def current_conversation():
    value = session.get("conversation_id")
    if isinstance(value, int) and value > 0:
        return value
    return None


@app.get(f"{BASE_PATH}/")
def index():
    return render_template("index.html")


@app.get(f"{BASE_PATH}/health")
def health():
    return jsonify(status="ok", commit=commit_sha())


@app.get(f"{BASE_PATH}/api/history")
def history():
    conversation_id = current_conversation()
    if conversation_id is None:
        return jsonify(messages=[])

    try:
        messages = db.get_messages(conversation_id)
        return jsonify(
            messages=[
                {"role": message["role"], "content": message["content"]}
                for message in messages
            ]
        )
    except Exception:
        app.logger.exception("History lookup failed")
        return jsonify(error="Tietokantavirhe"), 503


@app.post(f"{BASE_PATH}/api/new")
def new_conversation():
    session.pop("conversation_id", None)
    return jsonify(ok=True)


@app.post(f"{BASE_PATH}/api/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    prompt = payload.get("message")

    if not isinstance(prompt, str) or not prompt.strip():
        return jsonify(error="Kirjoita viesti."), 400
    if len(prompt) > 8000:
        return jsonify(error="Viesti on liian pitkä."), 413

    prompt = prompt.strip()
    conversation_id = current_conversation()

    try:
        if conversation_id is None:
            conversation_id = db.create_conversation()
            session["conversation_id"] = conversation_id
        db.add_message(conversation_id, "user", prompt)
    except Exception:
        app.logger.exception("User message storage failed")
        return jsonify(error="Viestin tallennus epäonnistui."), 503

    def generate():
        answer_parts = []
        try:
            with requests.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": True,
                },
                stream=True,
                timeout=(5, 180),
            ) as response:
                response.raise_for_status()
                for line in response.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    item = json.loads(line)
                    token = item.get("response", "")
                    if token:
                        answer_parts.append(token)
                        yield json.dumps(
                            {"token": token}, ensure_ascii=False
                        ) + "\n"
                    if item.get("done"):
                        break

            answer = "".join(answer_parts).strip()
            if answer:
                db.add_message(conversation_id, "assistant", answer)
            yield json.dumps({"done": True}) + "\n"
        except Exception:
            app.logger.exception("Ollama request failed")
            yield json.dumps(
                {"error": "Mallin vastaus epäonnistui."},
                ensure_ascii=False,
            ) + "\n"

    return Response(
        stream_with_context(generate()),
        mimetype="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8105)

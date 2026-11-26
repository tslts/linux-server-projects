"use strict";

const form = document.getElementById("chat-form");
const input = document.getElementById("message");
const messagesElement = document.getElementById("messages");
const statusElement = document.getElementById("status");
const sendButton = document.getElementById("send");
const newChatButton = document.getElementById("new-chat");

let busy = false;

function setBusy(value) {
    busy = value;
    input.disabled = value;
    sendButton.disabled = value;
    newChatButton.disabled = value;
    statusElement.textContent = value ? "Thinking..." : "Ready";
}

function addMessage(role, content) {
    const element = document.createElement("article");
    element.className = `chat-message ${role}`;

    const heading = document.createElement("h3");
    heading.textContent = role === "user" ? "You" : "Local AI";

    const text = document.createElement("p");
    text.className = "message-text";
    text.textContent = content;

    element.append(heading, text);
    messagesElement.appendChild(element);
    messagesElement.scrollTop = messagesElement.scrollHeight;

    return text;
}

function showError(message) {
    statusElement.textContent = message;
}

async function loadHistory() {
    try {
        const response = await fetch("/viikko5/api/history");

        if (!response.ok) {
            throw new Error("History request failed");
        }

        const data = await response.json();
        messagesElement.replaceChildren();

        if (!data.messages || data.messages.length === 0) {
            const welcome = document.createElement("p");
            welcome.className = "welcome";
            welcome.textContent = "Hey! I'm your local AI assistant.";
            messagesElement.appendChild(welcome);
            return;
        }

        for (const message of data.messages) {
            addMessage(message.role, message.content);
        }
    } catch (error) {
        console.error(error);
        showError("Could not load conversation history.");
    }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (busy) return;

    const prompt = input.value.trim();

    if (!prompt) {
        showError("Please enter a message.");
        return;
    }

    setBusy(true);
    addMessage("user", prompt);
    input.value = "";

    const answerElement = addMessage("assistant", "");
    let receivedAnswer = false;
    let streamError = null;

    try {
        const response = await fetch("/viikko5/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/x-ndjson"
            },
            body: JSON.stringify({ message: prompt })
        });

        if (!response.ok) {
            let message = "The request failed.";

            try {
                const data = await response.json();
                if (data.error) message = data.error;
            } catch (_) {
                // Keep the default error message.
            }

            throw new Error(message);
        }

        if (!response.body) {
            throw new Error("Streaming is not supported by this browser.");
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
            const { value, done } = await reader.read();

            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n");
            buffer = lines.pop() || "";

            for (const line of lines) {
                if (!line.trim()) continue;

                const item = JSON.parse(line);

                if (item.token) {
                    answerElement.textContent += item.token;
                    receivedAnswer = true;
                    messagesElement.scrollTop = messagesElement.scrollHeight;
                }

                if (item.error) {
                    streamError = item.error;
                }
            }
        }

        buffer += decoder.decode();

        if (buffer.trim()) {
            const item = JSON.parse(buffer);

            if (item.token) {
                answerElement.textContent += item.token;
                receivedAnswer = true;
            }

            if (item.error) {
                streamError = item.error;
            }
        }

        if (streamError) {
            throw new Error(streamError);
        }

        if (!receivedAnswer) {
            answerElement.textContent = "The model returned an empty response.";
        }

        statusElement.textContent = "Ready";
    } catch (error) {
        console.error(error);

        if (!receivedAnswer) {
            answerElement.textContent = "The response could not be completed.";
        }

        showError(error.message || "An unexpected error occurred.");
    } finally {
        setBusy(false);
        input.focus();
    }
});

newChatButton.addEventListener("click", async () => {
    if (busy) return;

    newChatButton.disabled = true;
    statusElement.textContent = "Starting a new conversation...";

    try {
        const response = await fetch("/viikko5/api/new", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Could not start a new conversation.");
        }

        messagesElement.replaceChildren();

        const welcome = document.createElement("p");
        welcome.className = "welcome";
        welcome.textContent = "Hey! I'm your local AI assistant.";
        messagesElement.appendChild(welcome);

        statusElement.textContent = "New conversation";
    } catch (error) {
        console.error(error);
        showError(error.message || "Could not start a new conversation.");
    } finally {
        newChatButton.disabled = false;
    }
});

loadHistory();

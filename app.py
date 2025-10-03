# app.py
import os
import requests
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API settings
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"

# Debug prints
print("🚀 Flask starting...")
print("🔑 API KEY starts with:", OPENAI_API_KEY[:7] if OPENAI_API_KEY else "None")
print("🤖 Using model:", OPENAI_MODEL)

# Flask setup
app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app, resources={r"/api/": {"origins": ""}})


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    if not OPENAI_API_KEY:
        return jsonify({"error": "OPENAI_API_KEY not configured"}), 500

    data = request.get_json(force=True)
    user_message = data.get("message", "").strip()
    history = data.get("history", [])

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Build messages
    messages = [{"role": "system", "content": "You are a helpful assistant."}]
    if isinstance(history, list):
        for entry in history:
            if entry.get("role") and entry.get("content"):
                messages.append({"role": entry["role"], "content": entry["content"]})
    messages.append({"role": "user", "content": user_message})

    payload = {
        "model": OPENAI_MODEL,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 512,
    }

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.post(OPENAI_API_URL, headers=headers, json=payload, timeout=30)
        print("🔎 Raw response:", resp.status_code, resp.text)  # DEBUG
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        print("❌ API error:", str(e))
        return jsonify({"error": "Network or OpenAI API error", "details": str(e)}), 502

    try:
        assistant_text = resp.json()["choices"][0]["message"]["content"]
    except Exception:
        assistant_text = str(resp.json())

    return jsonify({"reply": assistant_text})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
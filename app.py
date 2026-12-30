"""Workora Task 6: Flask app for cloud deployment."""

import os
from datetime import datetime, timezone
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    message = os.environ.get(
        "APP_MESSAGE",
        "Hello from my cloud-deployed Docker app!"
    )

    return (
        "<!doctype html><html><head>"
        "<meta name='viewport' content='width=device-width'>"
        "<title>Cloud Starter App</title></head>"
        "<body style='font-family:Arial,sans-serif;"
        "max-width:42rem;margin:3rem auto;padding:1rem'>"
        f"<h1>{message}</h1>"
        "<p>This Flask website is running in the cloud.</p>"
        f"<p>Server time: {now}</p>"
        "</body></html>"
    )

@app.route("/health")
def health():
    return jsonify(status="healthy"), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)

"""Workora Task 4: small Flask app for Docker practice."""
import os
from datetime import datetime, timezone
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return (
        "<!doctype html><html><head><meta name='viewport' content='width=device-width'>"
        "<title>Docker Starter App</title></head><body style='font-family:Arial,sans-serif;"
        "max-width:42rem;margin:3rem auto;padding:1rem'>"
        "<h1>Hello from my Docker container!</h1>"
        "<p>This Flask website is running inside a Docker container.</p>"
        f"<p>Server time: {now}</p></body></html>"
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)

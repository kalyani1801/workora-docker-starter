import os
import logging
from datetime import datetime, timezone
from flask import Flask, jsonify

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

APP_TITLE = os.environ.get("APP_TITLE", "My Cloud App")
APP_ENV = os.environ.get("APP_ENV", "production")
APP_VERSION = os.environ.get("APP_VERSION", "1.0")

@app.route("/")
def home():
    logger.info("Home page visited")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return (
        "<!doctype html><html><head>"
        "<meta name='viewport' content='width=device-width'>"
        f"<title>{APP_TITLE}</title></head>"
        "<body style='font-family:Arial,sans-serif;"
        "max-width:42rem;margin:3rem auto;padding:1rem'>"
        f"<h1>{APP_TITLE}</h1>"
        "<p>My Flask app is running in the cloud!</p>"
        f"<p>Environment: {APP_ENV}</p>"
        f"<p>Version: {APP_VERSION}</p>"
        f"<p>Server time: {now}</p>"
        "</body></html>"
    )

@app.route("/health")
def health():
    logger.info("Health check successful")
    return jsonify(
        status="ok",
        env=APP_ENV,
        version=APP_VERSION
    ), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port)

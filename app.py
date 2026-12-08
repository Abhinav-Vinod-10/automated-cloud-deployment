from flask import Flask, jsonify
import time
import os

app = Flask(__name__)

start_time = time.time()


@app.route("/")
def home():
    return jsonify({
        "application": "Automated Cloud Deployment System",
        "status": "Running",
        "version": "2.0.0"
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "uptime_seconds": round(time.time() - start_time, 2)
    })


@app.route("/info")
def info():
    return jsonify({
        "application": "Automated Cloud Deployment System",
        "version": "2.0.0",
        "environment": os.environ.get("APP_ENV", "development")
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
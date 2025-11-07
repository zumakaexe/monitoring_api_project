import os
from dotenv import load_dotenv

from flask import Flask, request, jsonify
from datetime import datetime
import logging
from pathlib import Path

from models import Metric
from storage import save_metric

app = Flask(__name__)
load_dotenv()
API_KEY = os.getenv("API_KEY", "CHANGE_ME_DEV_ONLY")

# ---------- LOGGING CONFIG ----------
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "api.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

logger = logging.getLogger(__name__)
# -----------------------------------


def check_api_key(req):
    key = req.headers.get("X-API-Key")
    return key == API_KEY


@app.route("/api/v1/health", methods=["GET"])
def health():
    logger.info("Health check called from %s", request.remote_addr)
    return jsonify({"status": "ok", "message": "monitoring API is running"}), 200


@app.route("/api/v1/metrics", methods=["POST"])
def receive_metrics():
    # Log de llegada de request
    logger.info(
        "POST /api/v1/metrics from %s headers=%s",
        request.remote_addr,
        dict(request.headers),
    )

    if not check_api_key(request):
        logger.warning("Unauthorized request from %s", request.remote_addr)
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()
    if not data:
        logger.warning("Invalid JSON from %s", request.remote_addr)
        return jsonify({"error": "Invalid or missing JSON"}), 400

    required_fields = ["host", "cpu_usage", "mem_usage", "disk_usage"]
    missing = [f for f in required_fields if f not in data]
    if missing:
        logger.warning(
            "Missing fields %s from %s payload=%s",
            missing,
            request.remote_addr,
            data,
        )
        return jsonify({"error": "Missing required fields", "missing": missing}), 400

    try:
        metric = Metric(
            host=data["host"],
            cpu_usage=float(data["cpu_usage"]),
            mem_usage=float(data["mem_usage"]),
            disk_usage=float(data["disk_usage"]),
            timestamp=datetime.utcnow(),
            source=data.get("source", "onprem"),
        )
    except (TypeError, ValueError) as e:
        logger.error("Error parsing metric from %s: %s", request.remote_addr, e)
        return jsonify({"error": "Invalid metric values"}), 400

    # Log + guardar en fichero
    logger.info("Metric received: %s", metric)
    save_metric(metric)

    return jsonify({
        "status": "stored",
        "metric": {
            "host": metric.host,
            "cpu_usage": metric.cpu_usage,
            "mem_usage": metric.mem_usage,
            "disk_usage": metric.disk_usage,
            "timestamp": metric.timestamp.isoformat() + "Z",
            "source": metric.source,
        }
    }), 201


if __name__ == "__main__":
    # host=0.0.0.0 para aceptar tráfico desde otras VMs
    app.run(host="0.0.0.0", port=5000, debug=True)

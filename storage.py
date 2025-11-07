# storage.py
import json
from pathlib import Path
from typing import Any

from models import Metric
from db import get_connection


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

METRICS_FILE = DATA_DIR / "metrics.jsonl"  # JSON por línea


def metric_to_dict(metric: Metric) -> dict[str, Any]:
    return {
        "host": metric.host,
        "cpu_usage": metric.cpu_usage,
        "mem_usage": metric.mem_usage,
        "disk_usage": metric.disk_usage,
        "timestamp": metric.timestamp.isoformat() + "Z",
        "source": metric.source,
    }


def save_metric_file(metric: Metric) -> None:
    """Guarda una métrica en el fichero JSONL (como antes)."""
    data = metric_to_dict(metric)
    with METRICS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(data) + "\n")


def save_metric_db(metric: Metric) -> None:
    """Guarda una métrica en la tabla 'metrics' de MariaDB."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO metrics (host, cpu_usage, mem_usage, disk_usage, source)
            VALUES (%s, %s, %s, %s, %s)
        """
        values = (
            metric.host,
            metric.cpu_usage,
            metric.mem_usage,
            metric.disk_usage,
            metric.source,
        )
        cursor.execute(sql, values)
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def save_metric(metric: Metric) -> None:
    """Wrapper que guarda tanto en fichero como en DB."""
    save_metric_file(metric)
    save_metric_db(metric)

# grafiek.py

from flask import Flask, render_template
from db import get_connection

app = Flask(__name__)


def get_latest_metrics(limit=20):
    """Lee las últimas 'limit' métricas de la tabla metrics."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # ts, host, cpu, mem, disk
        cursor.execute(
            """
            SELECT ts, host, cpu_usage, mem_usage, disk_usage
            FROM metrics
            ORDER BY ts DESC
            LIMIT %s
            """,
            (limit,),
        )
        rows = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    # rows está en orden DESC, lo invertimos para que el gráfico vaya en orden temporal
    rows.reverse()

    labels = [f"{r[0].strftime('%H:%M:%S')} ({r[1]})" for r in rows]
    cpu = [r[2] for r in rows]
    mem = [r[3] for r in rows]
    disk = [r[4] for r in rows]

    return labels, cpu, mem, disk


@app.route("/")
def index():
    labels, cpu, mem, disk = get_latest_metrics(limit=20)
    return render_template(
        "index.html",
        labels=labels,
        cpu=cpu,
        mem=mem,
        disk=disk,
    )


if __name__ == "__main__":
    # Puerto 5001 para no chocar con la API (5000)
    app.run(host="0.0.0.0", port=5001, debug=True)

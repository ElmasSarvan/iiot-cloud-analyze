import csv
import os
from datetime import datetime, timezone
from flask import Flask, jsonify, request

app = Flask(__name__)
CSV_FILE = "cloud_telemetry.csv"
TEMP_THRESHOLD = 26.0  # Tek esik degeri (°C)


def _to_float(val, default=0.0):
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "temperature", "humidity", "threshold", "all_leds", "status"])


@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "status": "ok",
        "service": "iiot-cloud-analyze",
        "threshold": TEMP_THRESHOLD
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True, silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON payload"}), 400

    temp_raw = data.get("temperature", data.get("t", 0.0))
    hum_raw = data.get("humidity", data.get("h", 0.0))

    temp = _to_float(temp_raw, 0.0)
    hum = _to_float(hum_raw, 0.0)

    all_leds = temp >= TEMP_THRESHOLD
    status = "THRESHOLD_EXCEEDED" if all_leds else "NORMAL"
    ts = datetime.now(timezone.utc).isoformat()

    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([ts, temp, hum, TEMP_THRESHOLD, all_leds, status])

    return jsonify({
        "stored": True,
        "temperature": temp,
        "humidity": hum,
        "threshold": TEMP_THRESHOLD,
        "all_leds": all_leds,
        "status": status
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
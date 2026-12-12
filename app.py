import csv
import os
from datetime import datetime
from flask import Flask, jsonify, request

app = Flask(__name__)
CSV_FILE = "cloud_telemetry.csv"
TEMP_THRESHOLD = 26.0  # Tek esik degeri (°C)

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "temperature", "humidity", "threshold", "all_leds", "status"])


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True)
    temp_val = data.get("temperature", data.get("t", 0.0))
    hum_val = data.get("humidity", data.get("h", 0.0))

    temp = float(temp_val)
    hum = float(hum_val)

    all_leds = temp >= TEMP_THRESHOLD
    status = "THRESHOLD_EXCEEDED" if all_leds else "NORMAL"
    ts = datetime.utcnow().isoformat()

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
    app.run(host="0.0.0.0", port=5000)
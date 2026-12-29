# Ocean — apne phone/computer par seekhne ke liye location demo
# Python 3.9+, Flask. Run: python app.py
# Safety: server sirf 127.0.0.1 (isi device) par chalta hai.
# Kisi aur ko track karna mana hai.

from flask import Flask, render_template, request, jsonify
from datetime import datetime, timezone
import threading

app = Flask(__name__)

_lock = threading.Lock()
_state = {"latest": None, "history": []}
MAX_HISTORY = 500


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/location", methods=["POST"])
def push_location():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "no json"}), 400
    try:
        lat = float(data["lat"])
        lng = float(data["lng"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "lat/lng required"}), 400
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        return jsonify({"error": "coords out of range"}), 400

    entry = {
        "lat": lat,
        "lng": lng,
        "acc": float(data.get("acc", 0)),
        "ts": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    with _lock:
        _state["latest"] = entry
        _state["history"].append(entry)
        if len(_state["history"]) > MAX_HISTORY:
            _state["history"] = _state["history"][-MAX_HISTORY:]
    return jsonify({"ok": True, "entry": entry})


@app.route("/api/locations", methods=["GET"])
def get_locations():
    with _lock:
        return jsonify({
            "latest": _state["latest"],
            "history": _state["history"][-100:],
        })


@app.route("/api/reset", methods=["POST"])
def reset():
    with _lock:
        _state["latest"] = None
        _state["history"] = []
    return jsonify({"ok": True})


if __name__ == "__main__":
    # Sirf isi device par. Bahar se koi access nahi.
    app.run(host="127.0.0.1", port=5000, debug=False)

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import math
import json
import os
import base64

app = Flask(__name__)
CORS(app)

# ---------------- PERSISTENCE ----------------
DATA_FILE = "user_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

user_profiles = load_data()
user_locations = {}

GLOBAL_BASELINE = {
    "typing_speed": 3.5,
    "swipe_velocity": 4.0,
    "decision_time": 3.0
}

# ---------------- INIT USER ----------------
def init_user(user_id):
    if user_id not in user_profiles:
        user_profiles[user_id] = {
            "count": 0,
            "mean": GLOBAL_BASELINE.copy(),
            "m2": {
                "typing_speed": 0,
                "swipe_velocity": 0,
                "decision_time": 0
            },
            "trust_score": 70
        }

# ---------------- UPDATE STATS ----------------
def update_stats(user_id, data):
    init_user(user_id)
    profile = user_profiles[user_id]

    profile["count"] += 1
    n = profile["count"]

    for key in ["typing_speed", "swipe_velocity", "decision_time"]:
        x = data.get(key)
        if x is None:
            continue

        mean = profile["mean"][key]
        m2 = profile["m2"][key]

        delta = x - mean
        mean += delta / n
        delta2 = x - mean
        m2 += delta * delta2

        profile["mean"][key] = mean
        profile["m2"][key] = m2

# ---------------- STD DEV ----------------
def get_std(user_id, key):
    profile = user_profiles[user_id]
    n = profile["count"]
    if n < 2:
        return 1.0
    return math.sqrt(profile["m2"][key] / (n - 1) or 1.0)

# ---------------- BEHAVIOR ----------------
def behavior_score(user_id, data):
    profile = user_profiles[user_id]
    score = 0
    reasons = []

    for key in ["typing_speed", "swipe_velocity", "decision_time"]:
        x = data.get(key)
        if x is None:
            continue

        mean = profile["mean"][key]
        std = get_std(user_id, key)

        if std == 0:
            continue

        z = abs((x - mean) / std)

        if z > 3:
            score += 30
            reasons.append(f"{key} extreme anomaly (z={round(z,2)})")
        elif z > 2:
            score += 15
            reasons.append(f"{key} moderate anomaly (z={round(z,2)})")

    return score, reasons

# ---------------- LOCATION ----------------
def location_score(user_id, lat, lon):
    score = 0
    reasons = []

    if lat is None or lon is None:
        return 25, ["Missing GPS location"]

    if user_id not in user_locations:
        user_locations[user_id] = (lat, lon)
        return 0, ["First location recorded"]

    old_lat, old_lon = user_locations[user_id]

    distance = ((lat - old_lat)**2 + (lon - old_lon)**2) ** 0.5

    if distance > 5:
        score += 35
        reasons.append("Sudden location jump detected")

    user_locations[user_id] = (lat, lon)

    return score, reasons

# ---------------- RISK ENGINE ----------------
def calculate_risk(data):
    base_score = 70
    reasons = {"behavior": [], "location": [], "rules": []}

    user_id = data.get("user_id", "default_user")
    amount = float(data.get("amount") or 0)
    lat = data.get("lat")
    lon = data.get("lon")
    device = data.get("device")

    init_user(user_id)
    profile = user_profiles[user_id]

    # controlled trust influence
    score = base_score + (profile["trust_score"] - 70) * 0.5

    # behavior
    b_score, b_reason = behavior_score(user_id, data)
    score -= b_score
    reasons["behavior"].extend(b_reason)

    # location
    l_score, l_reason = location_score(user_id, lat, lon)
    score -= l_score
    reasons["location"].extend(l_reason)

    # rules
    if amount > 20000:
        score -= 30
        reasons["rules"].append("High transaction amount")
    elif amount > 10000:
        score -= 15
        reasons["rules"].append("Medium transaction amount")

    if device == "unknown":
        score -= 20
        reasons["rules"].append("Untrusted device")

    hour = datetime.now().hour
    if hour >= 23 or hour <= 5:
        score -= 15
        reasons["rules"].append("Odd time transaction")

    # clamp score
    score = max(0, min(100, score))

    if score >= 75:
        risk_level = "LOW"
    elif score >= 50:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"

    return score, risk_level, reasons, score

# ---------------- TRANSACTION API ----------------
@app.route("/transaction", methods=["POST"])
def transaction():
    try:
        data = request.get_json(force=True)

        user_id = data.get("user_id", "default_user")

        score, risk_level, reasons, confidence = calculate_risk(data)
        update_stats(user_id, data)

        # decision aligned with score
        if score >= 75:
            decision = "ALLOW"
            user_profiles[user_id]["trust_score"] += 2
            capture_face = False
        elif score >= 50:
            decision = "VERIFY (OTP)"
            capture_face = False
        else:
            decision = "BLOCK"
            user_profiles[user_id]["trust_score"] -= 5
            capture_face = True

        user_profiles[user_id]["trust_score"] = max(
            0, min(100, user_profiles[user_id]["trust_score"])
        )

        save_data(user_profiles)

        return jsonify({
            "user_id": user_id,
            "risk_score": round(score, 2),
            "risk_level": risk_level,
            "confidence": confidence,
            "decision": decision,
            "capture_face": capture_face,
            "risk_factors": reasons,
            "trust_score": user_profiles[user_id]["trust_score"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500

# ---------------- FRAUD IMAGE CAPTURE ----------------
@app.route("/fraud_capture", methods=["POST"])
def fraud_capture():
    try:
        data = request.get_json(force=True)

        user_id = data.get("user_id", "unknown")
        image_data = data.get("image")

        if not image_data:
            return jsonify({"error": "No image received"}), 400

        # remove base64 header
        if "," in image_data:
            image_data = image_data.split(",")[1]

        # ✅ CREATE MAIN FOLDER
        base_folder = "fraud_images"
        if not os.path.exists(base_folder):
            os.makedirs(base_folder)

        # ✅ CREATE USER-SPECIFIC FOLDER
        user_folder = os.path.join(base_folder, f"user_{user_id}")
        if not os.path.exists(user_folder):
            os.makedirs(user_folder)

        # ✅ UNIQUE FILE NAME
        filename = os.path.join(
            user_folder,
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        )

        # ✅ SAVE IMAGE
        with open(filename, "wb") as f:
            f.write(base64.b64decode(image_data))

        print(f"✅ Image stored: {filename}")

        return jsonify({
            "status": "stored",
            "file": filename
        })

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500
# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
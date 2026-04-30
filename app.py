from actions.storage import log_fraud
from flask import Flask, request, jsonify
from models.trust_engine.final_score import calculate_final_trust
import cv2
import os
from datetime import datetime

app = Flask(__name__)

# Create folder for storing images
if not os.path.exists("logs/images"):
    os.makedirs("logs/images")


def capture_image():
    cam = cv2.VideoCapture(0)
    ret, frame = cam.read()

    if ret:
        filename = f"logs/images/user_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        cv2.imwrite(filename, frame)
        cam.release()
        return filename

    cam.release()
    return None


@app.route("/analyze_transaction", methods=["POST"])
def analyze_transaction():
    data = request.json

    result = calculate_final_trust(data)

    # Medium Risk → Fingerprint required
    if result["decision"] == "FINGERPRINT REQUIRED":
        if not data.get("fingerprint_verified", False):
            return jsonify({
                "status": "PENDING",
                "message": "Fingerprint required",
                "trust_score": result["trust_score"],
                "reasons": result["reasons"]
            })

    # High Risk → Capture image
    if result["decision"] == "HIGH RISK - CAPTURE IMAGE":
        image_path = capture_image()
        result["captured_image"] = image_path

        # LOG THE FRAUD
        log_fraud(data, result)

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
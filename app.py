from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

ENERGY_PER_MB = 0.81      # Wh per MB
CARBON_INTENSITY = 475   # gCO2 per kWh

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    url = data.get("url")

    if not url:
        return jsonify({"error": "URL is required"}), 400

    try:
        response = requests.get(url, timeout=10)
        size_bytes = len(response.content)
        size_mb = size_bytes / (1024 * 1024)

        energy_wh = size_mb * ENERGY_PER_MB
        carbon_g = (energy_wh / 1000) * CARBON_INTENSITY

        if carbon_g < 0.2:
            score = "A"
        elif carbon_g < 0.5:
            score = "B"
        elif carbon_g < 1:
            score = "C"
        elif carbon_g < 2:
            score = "D"
        else:
            score = "E"

        tips = []
        if size_mb > 2:
            tips.append("Compress images and reduce page size")
        if "script" in response.text.lower():
            tips.append("Reduce unnecessary JavaScript execution")
        if not tips:
            tips.append("Website is well optimized")

        return jsonify({
            "page_size_mb": round(size_mb, 2),
            "energy_wh": round(energy_wh, 3),
            "carbon_g": round(carbon_g, 3),
            "green_score": score,
            "tips": tips
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run()

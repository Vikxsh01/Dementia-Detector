# =============================================================
#  Dementia Detector — Flask Backend
#  File   : app.py
#  Run    : python app.py
#  Deps   : pip install flask flask-cors
#
#  Endpoints
#  ---------
#  GET  /          health check
#  POST /predict   MRI image   -> AD | HD
#  POST /speech    audio file  -> Dementia | Normal
#  POST /gait      video file  -> Abnormal | Normal
# =============================================================

import random
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)

CORS(
    app,
    resources={r"/*": {"origins": ["http://localhost:3000", "http://127.0.0.1:3000"]}},
    supports_credentials=False,
)

# Allowed extensions per modality
ALLOWED = {
    "mri":    {"jpg", "jpeg", "png"},
    "speech": {"mp3", "wav", "m4a", "ogg", "webm"},
    "gait":   {"mp4", "avi", "mov", "mkv", "webm"},
}


# ── Shared helpers ────────────────────────────────────────────
def get_ext(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def validate_file(modality: str):
    """
    Pull 'file' from the request and validate it for the given modality.
    Returns (file_object, None) on success or (None, error_response) on failure.
    """
    if "file" not in request.files:
        return None, (jsonify({"error": True, "message": "No file uploaded. Use key 'file'."}), 400)

    f = request.files["file"]

    if f.filename == "":
        return None, (jsonify({"error": True, "message": "No file selected."}), 400)

    ext = get_ext(f.filename)
    if ext not in ALLOWED[modality]:
        allowed_str = ", ".join(sorted(ALLOWED[modality])).upper()
        return None, (
            jsonify({"error": True, "message": f"Unsupported type '.{ext}'. Allowed: {allowed_str}."}),
            415,
        )

    return f, None


def rand_confidence() -> float:
    return round(random.uniform(0.70, 0.98), 4)


# ── Routes ────────────────────────────────────────────────────
@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "status":    "ok",
        "message":   "Flask server is running",
        "endpoints": [
            "POST /predict  — MRI image (JPG/PNG)",
            "POST /speech   — Audio file (MP3/WAV/M4A)",
            "POST /gait     — Video file (MP4/AVI/MOV)",
        ],
    })


@app.route("/predict", methods=["POST", "OPTIONS"], strict_slashes=False)
def predict():
    """MRI analysis — returns AD (Alzheimer's Disease) or HD (Healthy)."""
    if request.method == "OPTIONS":
        return jsonify({}), 200

    f, err = validate_file("mri")
    if err:
        return err

    # TODO: replace with real model — img_bytes = f.read()
    prediction = random.choice(["AD", "HD"])
    confidence = rand_confidence()
    other      = round(1.0 - confidence, 4)

    return jsonify({
        "prediction":    prediction,
        "confidence":    confidence,
        "probabilities": (
            {"AD": confidence, "HD": other}
            if prediction == "AD"
            else {"AD": other, "HD": confidence}
        ),
    }), 200


@app.route("/speech", methods=["POST", "OPTIONS"], strict_slashes=False)
def speech():
    """Speech analysis — returns Dementia or Normal."""
    if request.method == "OPTIONS":
        return jsonify({}), 200

    f, err = validate_file("speech")
    if err:
        return err

    # TODO: replace with real model — audio_bytes = f.read()
    prediction = random.choice(["Dementia", "Normal"])
    confidence = rand_confidence()
    other      = round(1.0 - confidence, 4)

    return jsonify({
        "prediction":    prediction,
        "confidence":    confidence,
        "probabilities": (
            {"Dementia": confidence, "Normal": other}
            if prediction == "Dementia"
            else {"Dementia": other, "Normal": confidence}
        ),
    }), 200


@app.route("/gait", methods=["POST", "OPTIONS"], strict_slashes=False)
def gait():
    """Gait analysis — returns Abnormal or Normal."""
    if request.method == "OPTIONS":
        return jsonify({}), 200

    f, err = validate_file("gait")
    if err:
        return err

    # TODO: replace with real model — video_bytes = f.read()
    prediction = random.choice(["Abnormal", "Normal"])
    confidence = rand_confidence()
    other      = round(1.0 - confidence, 4)

    return jsonify({
        "prediction":    prediction,
        "confidence":    confidence,
        "probabilities": (
            {"Abnormal": confidence, "Normal": other}
            if prediction == "Abnormal"
            else {"Abnormal": other, "Normal": confidence}
        ),
    }), 200


# ── Global error handlers ─────────────────────────────────────
@app.errorhandler(404)
def not_found(_):
    return jsonify({"error": True, "message": "Endpoint not found."}), 404

@app.errorhandler(405)
def method_not_allowed(_):
    return jsonify({"error": True, "message": "Method not allowed."}), 405

@app.errorhandler(500)
def server_error(_):
    return jsonify({"error": True, "message": "Internal server error."}), 500


# ── Entry point ───────────────────────────────────────────────
if __name__ == "__main__":
    print("\n  Dementia Detector - Flask API")
    print("  Health : http://localhost:5000/")
    print("  MRI    : POST http://localhost:5000/predict")
    print("  Speech : POST http://localhost:5000/speech")
    print("  Gait   : POST http://localhost:5000/gait\n")
    app.run(host="0.0.0.0", port=5000, debug=True)

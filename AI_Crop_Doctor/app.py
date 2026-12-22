"""
AI Crop Doctor - Professional AI-Based Smart Crop Disease Detection Platform
Backend: Flask, TensorFlow / Keras (MobileNetV2), OpenCV, SQLite
"""

import os
import json
import logging
import cv2
import numpy as np
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for
from werkzeug.utils import secure_filename

import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

from database import (
    init_db,
    save_prediction,
    get_prediction_history,
    delete_prediction_record,
    get_analytics_summary,
    get_crops_list,
    get_diseases_list,
    get_disease_by_clean_name,
    get_market_data,
    get_schemes_data
)
from assistant import process_assistant_query

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CropDoctor")

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize SQLite database
init_db()

# --- LOAD AI MODEL & CLASSES ---
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "crop_model_v2.keras")
logger.info(f"Loading deep learning model from {MODEL_PATH}...")
try:
    model = load_model(MODEL_PATH)
    logger.info("MobileNetV2 model loaded successfully!")
except Exception as e:
    logger.error(f"Error loading model: {e}")
    model = None

# Model 19 Classes (MobileNetV2)
class_names = [
    'Apple___Apple_scab',
    'Apple___Black_rot',
    'Apple___Cedar_apple_rust',
    'Apple___healthy',

    'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
    'Corn_(maize)___Common_rust_',
    'Corn_(maize)___Northern_Leaf_Blight',
    'Corn_(maize)___healthy',

    'Grape___Black_rot',
    'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
    'Grape___healthy',

    'Potato___Early_blight',
    'Potato___Late_blight',
    'Potato___healthy',

    'Tomato___Early_blight',
    'Tomato___Late_blight',
    'Tomato___Leaf_Mold',
    'Tomato___Septoria_leaf_spot',
    'Tomato___healthy'
]

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def run_leaf_inference(filepath):
    """
    Performs image validation via OpenCV and executes the MobileNetV2 disease detection model.
    Returns: (predicted_class_raw, clean_name, crop_name, disease_only, confidence, status, severity, disease_info)
    """
    # 1. OpenCV Image Verification
    img_cv = cv2.imread(filepath)
    if img_cv is None:
        raise ValueError("Uploaded file is not a valid or readable image file.")
    h, w, c = img_cv.shape
    if h < 60 or w < 60:
        raise ValueError("Image resolution is too low for reliable diagnostic analysis (minimum 60x60 px).")

    # 2. Image Preprocessing for Model
    img = image.load_img(filepath, target_size=(224, 224))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0  # Normalize as trained

    # 3. Model Prediction
    prediction = model.predict(img_array)
    confidence = round(float(np.max(prediction)) * 100, 2)
    predicted_class = class_names[int(np.argmax(prediction))]

    # 4. Clean Display Names
    clean_name = predicted_class.replace("___", " — ").replace("_", " ")
    
    # Extract crop and disease name
    parts = clean_name.split(" — ")
    crop_name = parts[0].strip()
    disease_only = parts[1].strip() if len(parts) > 1 else "Unknown"

    # Status & Severity
    if "healthy" in predicted_class.lower():
        status = "Healthy"
        severity = "None"
    else:
        status = "Disease Detected"
        if confidence > 90 and any(w in predicted_class.lower() for w in ['late_blight', 'black_rot', 'northern']):
            severity = "Severe"
        elif confidence > 75:
            severity = "High"
        else:
            severity = "Moderate"

    # 5. Query Rich Knowledge Base from SQLite
    disease_info = get_disease_by_clean_name(clean_name)
    if not disease_info:
        # Fallback guidance if not in exact dictionary
        disease_info = {
            "pathogen": "Botanical Pathogen",
            "symptoms": f"Visible leaf spotting, discoloration, or lesions characteristic of {disease_only}.",
            "causes": "Environmental moisture, humidity, spore dispersal, or microclimatic stress.",
            "treatment": "Apply targeted copper fungicide or broad-spectrum systemic fungicide according to agricultural extension guidelines.",
            "prevention": "Avoid overhead watering, practice crop rotation, and remove infected plant debris promptly.",
            "local_remedies": "Neem oil spray (0.5%) or dilute baking soda solution (5g/L) for initial containment.",
            "cost_effective": "Pruning affected lower foliage and spacing rows for aeration reduces chemical need.",
            "fertilizer": "Maintain balanced NPK fertilization; avoid excessive nitrogen."
        }

    return (predicted_class, clean_name, crop_name, disease_only, confidence, status, severity, disease_info)

# ==================== WEB ROUTES ====================

@app.route("/")
def index():
    """Renders the main upgraded AI Crop Doctor platform interface."""
    return render_template("index.html")

@app.route("/dashboard")
def dashboard_view():
    return render_template("index.html", default_tab="dashboard")

@app.route("/detection")
def detection_view():
    return render_template("index.html", default_tab="detection")

# ==================== API ENDPOINTS ====================

@app.route("/api/predict", methods=["POST"])
def api_predict():
    """
    Main AI Disease Detection API endpoint.
    Accepts leaf photo, verifies with OpenCV, executes model, stores to SQLite,
    and returns comprehensive structured diagnosis.
    """
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file part in the request."}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "No image selected for analysis."}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "error": "Invalid file format. Please upload a JPEG, PNG, or WebP image."
        }), 400

    try:
        # Save file with timestamped unique name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = f"{timestamp}_{secure_filename(file.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], safe_name)
        file.save(filepath)

        # Run model inference
        raw_cls, clean_name, crop_name, disease_only, confidence, status, severity, d_info = run_leaf_inference(filepath)

        # Relative web path for display
        web_image_path = f"/uploads/{safe_name}"

        # Save record into SQLite database
        pred_id = save_prediction(
            crop_name=crop_name,
            disease_name=clean_name,
            raw_class=raw_cls,
            confidence=confidence,
            status=status,
            severity=severity,
            image_path=web_image_path,
            treatment_summary=d_info.get("treatment", "Standard agricultural guidance")[:200]
        )

        return jsonify({
            "success": True,
            "prediction_id": pred_id,
            "crop": crop_name,
            "disease": disease_only,
            "full_prediction": clean_name,
            "confidence": confidence,
            "status": status,
            "severity": severity,
            "image_url": web_image_path,
            "details": {
                "pathogen": d_info.get("pathogen", "N/A"),
                "symptoms": d_info.get("symptoms", "N/A"),
                "causes": d_info.get("causes", "N/A"),
                "treatment": d_info.get("treatment", "N/A"),
                "prevention": d_info.get("prevention", "N/A"),
                "local_remedies": d_info.get("local_remedies", "N/A"),
                "cost_effective": d_info.get("cost_effective", "N/A"),
                "fertilizer": d_info.get("fertilizer", "N/A")
            }
        })

    except Exception as e:
        logger.exception("Inference error occurred")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/predict-sample", methods=["POST"])
def api_predict_sample():
    """
    Analyzes one of the pre-loaded sample leaves directly for instant demo testing.
    """
    data = request.get_json() or {}
    sample_key = data.get("sample_key", "tomato_early_blight")
    
    sample_map = {
        "tomato_early_blight": "static/samples/sample_tomato_early_blight.jpg",
        "healthy_leaf": "static/samples/sample_healthy_leaf.jpg"
    }

    relative_path = sample_map.get(sample_key, sample_map["tomato_early_blight"])
    filepath = os.path.join(os.path.dirname(__file__), relative_path)

    if not os.path.exists(filepath):
        return jsonify({"success": False, "error": "Sample leaf image not found."}), 404

    try:
        raw_cls, clean_name, crop_name, disease_only, confidence, status, severity, d_info = run_leaf_inference(filepath)

        web_image_path = f"/{relative_path.replace(os.sep, '/')}"

        pred_id = save_prediction(
            crop_name=crop_name,
            disease_name=clean_name,
            raw_class=raw_cls,
            confidence=confidence,
            status=status,
            severity=severity,
            image_path=web_image_path,
            treatment_summary=d_info.get("treatment", "Standard agricultural guidance")[:200]
        )

        return jsonify({
            "success": True,
            "prediction_id": pred_id,
            "crop": crop_name,
            "disease": disease_only,
            "full_prediction": clean_name,
            "confidence": confidence,
            "status": status,
            "severity": severity,
            "image_url": web_image_path,
            "details": {
                "pathogen": d_info.get("pathogen", "N/A"),
                "symptoms": d_info.get("symptoms", "N/A"),
                "causes": d_info.get("causes", "N/A"),
                "treatment": d_info.get("treatment", "N/A"),
                "prevention": d_info.get("prevention", "N/A"),
                "local_remedies": d_info.get("local_remedies", "N/A"),
                "cost_effective": d_info.get("cost_effective", "N/A"),
                "fertilizer": d_info.get("fertilizer", "N/A")
            }
        })
    except Exception as e:
        logger.exception("Sample inference error")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/history", methods=["GET"])
def api_history():
    """Returns past prediction records from SQLite."""
    history = get_prediction_history(limit=100)
    return jsonify({"success": True, "records": history})

@app.route("/api/history/<int:pred_id>", methods=["DELETE"])
def api_delete_history(pred_id):
    """Deletes a prediction record from SQLite."""
    success = delete_prediction_record(pred_id)
    return jsonify({"success": success})

@app.route("/api/analytics", methods=["GET"])
def api_analytics():
    """Aggregates authentic SQLite data for Chart.js dashboards."""
    summary = get_analytics_summary()
    return jsonify({"success": True, "data": summary})

@app.route("/api/crops", methods=["GET"])
def api_crops():
    """Returns crops catalog with optional search & category filter."""
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "All").strip()
    crops = get_crops_list(search_query=search, category=category)
    return jsonify({"success": True, "crops": crops})

@app.route("/api/diseases", methods=["GET"])
def api_diseases():
    """Returns disease knowledge encyclopedia with search & crop filter."""
    search = request.args.get("search", "").strip()
    crop = request.args.get("crop", "All").strip()
    diseases = get_diseases_list(search_query=search, crop_filter=crop)
    return jsonify({"success": True, "diseases": diseases})

@app.route("/api/market", methods=["GET"])
def api_market():
    """Returns verified Mandi price data and trends."""
    prices = get_market_data()
    return jsonify({"success": True, "prices": prices})

@app.route("/api/schemes", methods=["GET"])
def api_schemes():
    """Returns government support schemes."""
    schemes = get_schemes_data()
    return jsonify({"success": True, "schemes": schemes})

@app.route("/api/assistant", methods=["POST"])
def api_assistant():
    """Handles AI agricultural chat questions."""
    data = request.get_json() or {}
    message = data.get("message", "")
    reply = process_assistant_query(message)
    return jsonify({"success": True, "reply": reply})

# ==================== LEGACY FALLBACK ROUTES ====================

@app.route("/predict", methods=["POST"])
def legacy_predict():
    """Preserves legacy form POST behavior for backwards compatibility."""
    if 'file' not in request.files:
        return redirect(url_for('index'))

    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('index'))

    safe_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secure_filename(file.filename)}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], safe_name)
    file.save(filepath)

    try:
        raw_cls, clean_name, crop_name, disease_only, confidence, status, severity, d_info = run_leaf_inference(filepath)
        web_image_path = f"/uploads/{safe_name}"

        save_prediction(
            crop_name=crop_name,
            disease_name=clean_name,
            raw_class=raw_cls,
            confidence=confidence,
            status=status,
            severity=severity,
            image_path=web_image_path,
            treatment_summary=d_info.get("treatment", "")[:200]
        )

        return render_template(
            "result.html",
            prediction=clean_name,
            confidence=confidence,
            image_path=safe_name,
            treatment=d_info.get("treatment", "Standard treatment"),
            fertilizer=d_info.get("fertilizer", "Standard fertilizer"),
            status=f"🟢 {status}" if status == "Healthy" else f"🔴 {status}",
            severity=severity,
            symptoms=d_info.get("symptoms", "")
        )
    except Exception as e:
        logger.error(f"Legacy predict error: {e}")
        return redirect(url_for('index'))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serves uploaded leaf photos."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == "__main__":
    logger.info("Starting AI Crop Doctor Server at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
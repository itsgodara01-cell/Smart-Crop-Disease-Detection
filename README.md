# 🌾 AI Crop Doctor – Smart Agriculture Through Artificial Intelligence

**AI Crop Doctor** is a production-grade, deep learning-powered agricultural intelligence platform designed to protect crops, diagnose botanical pathologies from leaf photographs, and provide immediate, actionable agronomist guidance for farmers and agricultural professionals.

---

## 🌟 Key Features

### 1. 🔍 AI-Powered Crop Disease Detection
- **Instant Diagnostic Classification**: Runs an optimized **MobileNetV2** Convolutional Neural Network (CNN) trained with transfer learning.
- **Computer Vision Verification**: Preprocesses and verifies leaf integrity with **OpenCV**.
- **Interactive Leaf Uploader**: Drag-and-drop file upload, format validation (`JPG`, `PNG`, `WebP`), file size limits, and live image preview.
- **One-Click Verified Samples**: Instant testing with sample leaves (Tomato Early Blight, Healthy Leaf).
- **Five-Tab Agronomic Guidance**:
  1. **Description & Biology**: Pathogen identification, visual symptoms, and environmental causes.
  2. **Recommended Treatment**: Scientifically recommended chemical fungicides, dosages, and spray timings.
  3. **Prevention & Cultural Hygiene**: Irrigation practices, pruning, crop rotation, and resistant cultivars.
  4. **Local & Organic Remedies**: Neem oil sprays, Bordeaux mixture, baking soda solutions, and bio-controls.
  5. **Cost-Effective Solutions & Soil Nutrition**: Low-cost sanitation, NPK balance, and fertilizer recommendations.

### 2. 📊 Interactive Analytics Dashboard (Chart.js)
- **Live Database Telemetry**: All metrics and distributions are queried dynamically from the local SQLite database.
- **Multi-Chart Analytics**:
  - *Crop-wise Prediction Distribution* (Doughnut Chart)
  - *Healthy vs Diseased Ratio* (Pie Chart)
  - *Monthly Diagnosis Activity Trends* (Line Chart)
  - *Top Detected Pathology Frequency* (Horizontal Bar Chart)
- **Real-Time Counters**: Supported crops, disease classes, total predictions, and average confidence score.

### 3. 🌿 Crop Library & Disease Encyclopedia
- **Comprehensive Crop Profiles**: Horticultural data, optimal temperatures, watering needs, soil types, and common diseases for Apple, Tomato, Potato, Corn, Grape, Rice, Wheat, Cotton, Bell Pepper, and Sugarcane.
- **Disease Encyclopedia**: Searchable and filterable plant pathology library with pathogen details, causes, symptoms, and remedies.

### 4. 📈 Market Analysis & Mandi Rates
- **Verified APMC Mandi Benchmarks**: Real wholesale prices (Modal, Min, Max in ₹/quintal) across major agricultural markets (Azadpur, Nashik, Kolar, Agra, Hooghly, Sopore, Shimla).
- **Price Trend Indicators**: Real-time trend status (Up, Down, Stable) and demand index.
- **Commodity Price Comparison Chart**: Dynamic Chart.js benchmark comparing average mandi prices across crops.

### 5. 🏛️ Government Support Schemes
- **Farmer Welfare Integration**: Verified support programmes including **PM-KISAN**, **Pradhan Mantri Fasal Bima Yojana (PMFBY)**, **Soil Health Card Scheme**, **Paramparagat Krishi Vikas Yojana (PKVY)**, and **SMAM Farm Mechanization**.
- **Direct Portal Links**: Verified links to official `.gov.in` application portals.

### 6. 🕒 Dynamic Prediction History
- **SQLite Relational Persistence**: Automatically records every leaf scan with thumbnail, crop type, diagnosed disease, confidence percentage, severity level, status, and timestamp.
- **Audit & Export**: Search and filter records, delete records, or export the entire diagnostic audit log to **CSV**.

### 7. 🤖 Dr. Crop AI Assistant
- **Rule-Grounded Agricultural AI**: Interactive chat modal providing plant pathology advice, fertilizer scheduling, organic remedies, and government scheme information.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.11, Flask 3.x, Werkzeug |
| **Deep Learning** | TensorFlow 2.x, Keras (MobileNetV2 Transfer Learning) |
| **Image Processing** | OpenCV (`cv2`), Pillow (PIL) |
| **Database** | SQLite (`crop_doctor.db`) with relational tables |
| **Frontend** | Modern Vanilla HTML5, CSS3 (Custom Design System), JavaScript (ES6+) |
| **Visualizations** | Chart.js |
| **Icons & Fonts** | FontAwesome 6, Google Fonts (*Outfit*, *Plus Jakarta Sans*) |

---

## 📂 Project Directory Structure

```
AI_Crop_Doctor/
├── run.bat                          # One-click Windows Batch execution script
├── run.ps1                          # PowerShell launcher script
├── AI_Crop_Doctor/
│   ├── app.py                       # Main Flask web application & REST API
│   ├── database.py                  # SQLite schema, query helpers & seed data
│   ├── assistant.py                 # Dr. Crop AI Assistant knowledge engine
│   ├── crop_doctor.db               # SQLite database file
│   ├── requirements.txt             # Python package dependencies
│   ├── README.md                    # Project documentation
│   ├── model/
│   │   └── crop_model_v2.keras      # Trained MobileNetV2 Deep Learning Model (19 Classes)
│   ├── dataset_tools/
│   │   ├── prepare_dataset.py       # Dataset cleaning, deduplication & 80/10/10 split
│   │   ├── train_model.py           # Production MobileNetV2 transfer learning script
│   │   └── DATASET_AND_TRAINING_GUIDE.md # Expansion guide for 38+ PlantVillage classes
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css            # Dark Navy & Emerald Green Design System
│   │   ├── js/
│   │   │   └── app.js               # SPA navigation, upload handling, Chart.js logic
│   │   ├── images/
│   │   │   └── hero_banner.jpg      # Agricultural agritech hero artwork
│   │   └── samples/                 # Quick-test sample leaf images
│   │       ├── sample_tomato_early_blight.jpg
│   │       └── sample_healthy_leaf.jpg
│   ├── templates/
│   │   ├── index.html               # Main SPA application template (10 sections)
│   │   └── result.html              # Diagnostic report template
│   └── uploads/                     # Storage for user-uploaded leaf photos
```

---

## 🚀 How to Run Locally

### Prerequisites
- Python 3.10 or 3.11 installed (TensorFlow 2.x compatible).
- (Optional) `uv` or standard Python `pip`.

### Method 1: One-Click Execution (Recommended)
Double-click `run.bat` in the root folder, or in PowerShell:
```powershell
.\run.ps1
```

### Method 2: Manual Setup in Visual Studio Code

1. **Open Workspace**:
   Open the `AI_Crop_Doctor` folder in Visual Studio Code.

2. **Create Virtual Environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate Environment**:
   - Windows (PowerShell):
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - Windows (Command Prompt):
     ```cmd
     .venv\Scripts\activate.bat
     ```
   - Linux / macOS:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Start Flask Server**:
   ```bash
   python app.py
   ```

6. **Open Web Browser**:
   Navigate to: **`http://127.0.0.1:5000`**

---

## 🔬 Dataset Expansion & Model Training

To expand detection from 19 classes to 38+ classes (e.g. PlantVillage full taxonomy):

1. **Download Dataset**:
   Download the PlantVillage dataset from [Mendeley Data](https://data.mendeley.com/datasets/tywbtsjrjv/1) or Kaggle.
2. **Clean & Split Images**:
   ```bash
   python dataset_tools/prepare_dataset.py
   ```
   *Verifies image bytes with OpenCV/PIL, removes duplicate MD5 hashes, and splits 80/10/10 into train/val/test.*
3. **Train Transfer Learning Model**:
   ```bash
   python dataset_tools/train_model.py --data_dir dataset/processed --output_model model/crop_model_v3.keras --epochs1 10 --epochs2 15
   ```
4. **Deploy**:
   Update `MODEL_PATH` in `app.py` to point to `crop_model_v3.keras`. See [DATASET_AND_TRAINING_GUIDE.md](file:///c:/Users/HP/Downloads/AI_Crop_Doctor/AI_Crop_Doctor/dataset_tools/DATASET_AND_TRAINING_GUIDE.md) for full instructions.

---

## 🌐 Production Deployment Guide

### Deploying on Render / Railway

1. Add `gunicorn` to `requirements.txt`:
   ```
   gunicorn>=21.2.0
   ```
2. Create a `Procfile` in `AI_Crop_Doctor/`:
   ```
   web: gunicorn app:app --workers 2 --timeout 120
   ```
3. In Render / Railway dashboard:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - Ensure minimum 2GB RAM instance for TensorFlow model inference.

### Deploying with Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y libgl1-mesa-glx libglib2.0-0 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app", "--workers", "2", "--timeout", "120"]
```

---

## ⚖️ Agricultural & Legal Disclaimer

*AI Crop Doctor is intended as an assistive diagnostic platform and educational agricultural tool. While our deep learning models achieve high accuracy on standardized benchmark datasets, real-world symptoms may vary due to mixed infections, nutrient deficiencies, or soil salinity. Always consult local agricultural extension officers or certified agronomists before undertaking large-scale chemical pesticide applications.*

---

© 2026 **AI Crop Doctor** | Built with TensorFlow, Flask, and OpenCV.

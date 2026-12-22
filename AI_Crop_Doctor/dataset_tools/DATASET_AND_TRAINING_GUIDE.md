# 🌾 AI Crop Doctor: Dataset Preparation & Model Expansion Guide

This comprehensive guide describes how to expand the AI Crop Doctor detection capabilities from 19 classes to **38+ classes** using the **PlantVillage** and Kaggle Agricultural Datasets.

---

## 1. Publicly Available Agricultural Datasets

To expand your crop disease detection taxonomy with verified, high-quality botanical images:

1. **PlantVillage Dataset (Mendeley / Kaggle)**:
   - Contains **54,305 images** across **38 classes** (14 crop species).
   - Covers: Apple, Blueberry, Cherry, Corn (Maize), Grape, Orange, Peach, Bell Pepper, Potato, Raspberry, Soybean, Squash, Strawberry, and Tomato.
   - [PlantVillage on Mendeley Data](https://data.mendeley.com/datasets/tywbtsjrjv/1)
   - [Kaggle PlantVillage Dataset](https://www.kaggle.com/datasets/emmarex/plantdisease)

2. **Rice Leaf Disease Dataset (UCI / Kaggle)**:
   - Covers Rice Bacterial Leaf Blight, Brown Spot, Leaf Smut.

3. **Cotton Disease Dataset**:
   - Covers Cotton Bacterial Blight, Curl Virus, Fusarium Wilt.

---

## 2. Directory Structure Setup

Create your dataset directories as follows:

```
AI_Crop_Doctor/
└── dataset/
    ├── raw/
    │   ├── Apple___Apple_scab/
    │   ├── Apple___Black_rot/
    │   ├── Apple___healthy/
    │   ├── Tomato___Early_blight/
    │   ├── Tomato___Late_blight/
    │   └── ... (all 38+ class folders)
    └── processed/
        ├── train/
        ├── val/
        ├── test/
        └── dataset_summary.json
```

---

## 3. Data Cleaning & Preprocessing Pipeline

Run the automated preparation script:

```bash
cd AI_Crop_Doctor
python dataset_tools/prepare_dataset.py
```

### What `prepare_dataset.py` does:
1. **Integrity Verification**: Decodes every image with PIL/OpenCV to filter out corrupted or truncated byte streams.
2. **Duplicate Removal**: Calculates MD5 perceptual hashes across images to eliminate identical and near-identical duplicate frames.
3. **Class Balancing & Stratified Splitting**: Splits images into **80% Training**, **10% Validation**, and **10% Testing** while preserving class proportions.
4. **Summary Export**: Generates `dataset/processed/dataset_summary.json` containing class counts, rejected files, and distribution metrics.

---

## 4. MobileNetV2 Transfer Learning Pipeline

Train your new model using the GPU-optimized training script:

```bash
python dataset_tools/train_model.py --data_dir dataset/processed --output_model model/crop_model_v3.keras --epochs1 10 --epochs2 15 --batch_size 32
```

### Two-Phase Training Strategy:
- **Phase 1 (Frozen Backbone)**:
  - MobileNetV2 pre-trained on ImageNet extracts spatial leaf features.
  - Custom classification head (GlobalAveragePooling2D + BatchNorm + Dense(256) + Dropout(0.4) + Dense(38, softmax)) trains with Adam ($\text{lr} = 10^{-3}$).
- **Phase 2 (Fine-Tuning Top Layers)**:
  - Top layers of MobileNetV2 are unfrozen.
  - Model is fine-tuned at a lower learning rate ($\text{lr} = 10^{-5}$) to adapt subtle leaf vein and lesion patterns.
- **Callbacks**:
  - `EarlyStopping`: Prevents overfitting by monitoring validation loss.
  - `ReduceLROnPlateau`: Dynamically cuts learning rate when progress plateaus.
  - `ModelCheckpoint`: Automatically preserves the weights with highest validation accuracy.

---

## 5. Integrating the New Model into AI Crop Doctor

Once training reaches >95% accuracy and produces `crop_model_v3.keras` and `crop_model_v3_classes.json`:

1. Copy the new `.keras` file to `model/crop_model_v3.keras`.
2. Update line 15 in `app.py`:
   ```python
   model = load_model("model/crop_model_v3.keras")
   ```
3. Load the corresponding classes from the exported JSON file:
   ```python
   with open("model/crop_model_v3_classes.json") as f:
       class_names = json.load(f)
   ```
4. Restart the web server with `run.bat` or `python app.py`. All newly trained crops will immediately be diagnosed by AI Crop Doctor!

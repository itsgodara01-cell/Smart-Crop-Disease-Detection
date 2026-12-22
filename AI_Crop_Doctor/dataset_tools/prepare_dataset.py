"""
Dataset Preparation and Cleaning Tool for AI Crop Doctor.
Organizes raw plant pathology images, verifies image integrity with OpenCV/PIL,
removes duplicate images via hashing, checks class distribution, and splits
into Train, Validation, and Test sets (80 / 10 / 10).
"""

import os
import shutil
import hashlib
import json
import random
from collections import defaultdict
from PIL import Image

# Target 38+ Classes for PlantVillage Expansion
SUPPORTED_CLASSES = [
    # Apple
    "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
    # Blueberry
    "Blueberry___healthy",
    # Cherry
    "Cherry_(including_sour)___Powdery_mildew", "Cherry_(including_sour)___healthy",
    # Corn (Maize)
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot", "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight", "Corn_(maize)___healthy",
    # Grape
    "Grape___Black_rot", "Grape___Esca_(Black_Measles)", "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Grape___healthy",
    # Orange
    "Orange___Haunglongbing_(Citrus_greening)",
    # Peach
    "Peach___Bacterial_spot", "Peach___healthy",
    # Pepper (Bell)
    "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy",
    # Potato
    "Potato___Early_blight", "Potato___Late_blight", "Potato___healthy",
    # Raspberry
    "Raspberry___healthy",
    # Soybean
    "Soybean___healthy",
    # Squash
    "Squash___Powdery_mildew",
    # Strawberry
    "Strawberry___Leaf_scorch", "Strawberry___healthy",
    # Tomato
    "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight", "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot", "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot", "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy"
]

def calculate_file_hash(filepath, chunk_size=8192):
    """Calculates MD5 hash of an image file to detect exact duplicates."""
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception:
        return None

def verify_and_clean_image(filepath, target_size=(224, 224)):
    """
    Verifies that the image is not corrupt, converts to RGB, and checks minimum size.
    Returns True if valid, False if corrupt.
    """
    try:
        with Image.open(filepath) as img:
            img.verify()  # Verify integrity
        # Reopen to test decoding
        with Image.open(filepath) as img:
            rgb_img = img.convert('RGB')
            w, h = rgb_img.size
            if w < 50 or h < 50:
                return False
        return True
    except Exception:
        return False

def prepare_dataset(raw_dir, output_dir, train_ratio=0.80, val_ratio=0.10, test_ratio=0.10):
    """
    Cleans raw images, removes duplicates, balances/reports classes,
    and splits into train/val/test directories.
    """
    print(f"=== AI Crop Doctor: Dataset Preparation ===")
    print(f"Source Directory: {raw_dir}")
    print(f"Output Directory: {output_dir}")

    if not os.path.exists(raw_dir):
        print(f"[Error] Raw dataset directory '{raw_dir}' does not exist.")
        return

    # Create target directory structure
    splits = ['train', 'val', 'test']
    for s in splits:
        os.makedirs(os.path.join(output_dir, s), exist_ok=True)

    seen_hashes = set()
    stats = defaultdict(lambda: {'total': 0, 'corrupt': 0, 'duplicate': 0, 'valid': 0})
    class_images = defaultdict(list)

    # Scan and validate
    for root, dirs, files in os.walk(raw_dir):
        class_name = os.path.basename(root)
        if not files or root == raw_dir:
            continue

        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            if ext not in ['.jpg', '.jpeg', '.png', '.bmp', '.webp']:
                continue

            filepath = os.path.join(root, filename)
            stats[class_name]['total'] += 1

            # 1. Verify integrity
            if not verify_and_clean_image(filepath):
                stats[class_name]['corrupt'] += 1
                continue

            # 2. Duplicate detection
            f_hash = calculate_file_hash(filepath)
            if not f_hash or f_hash in seen_hashes:
                stats[class_name]['duplicate'] += 1
                continue

            seen_hashes.add(f_hash)
            stats[class_name]['valid'] += 1
            class_images[class_name].append(filepath)

    print(f"\nDiscovered {len(class_images)} valid classes across raw data.")

    # Split and copy
    total_train, total_val, total_test = 0, 0, 0

    for class_name, file_list in class_images.items():
        random.seed(42)
        random.shuffle(file_list)

        n = len(file_list)
        n_train = int(n * train_ratio)
        n_val = int(n * val_ratio)

        train_files = file_list[:n_train]
        val_files = file_list[n_train:n_train + n_val]
        test_files = file_list[n_train + n_val:]

        for s, files in [('train', train_files), ('val', val_files), ('test', test_files)]:
            dest_dir = os.path.join(output_dir, s, class_name)
            os.makedirs(dest_dir, exist_ok=True)
            for src_path in files:
                dest_file = os.path.join(dest_dir, os.path.basename(src_path))
                shutil.copy2(src_path, dest_file)

        total_train += len(train_files)
        total_val += len(val_files)
        total_test += len(test_files)

    summary = {
        "classes_count": len(class_images),
        "total_train_images": total_train,
        "total_val_images": total_val,
        "total_test_images": total_test,
        "split_ratio": f"{int(train_ratio*100)}/{int(val_ratio*100)}/{int(test_ratio*100)}",
        "class_breakdown": dict(stats)
    }

    summary_path = os.path.join(output_dir, "dataset_summary.json")
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"\nDataset Preparation Complete!")
    print(f"Summary written to: {summary_path}")
    print(f"Train images: {total_train} | Val images: {total_val} | Test images: {total_test}")

if __name__ == "__main__":
    # Example execution defaults
    prepare_dataset(
        raw_dir="dataset/raw",
        output_dir="dataset/processed"
    )

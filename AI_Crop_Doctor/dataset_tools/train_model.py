"""
MobileNetV2 Transfer Learning Model Training Pipeline for AI Crop Doctor.
Supports multi-class crop disease classification (up to 38+ PlantVillage classes).
Includes data augmentation, two-phase fine-tuning, learning rate scheduling,
early stopping, and best model export to .keras format.
"""

import os
import argparse
import json
import tensorflow as tf
from tensorflow.keras import layers, models, optimizers, callbacks
from tensorflow.keras.applications import MobileNetV2

def build_augmentation_layer():
    """Builds Keras sequential preprocessing & augmentation layers."""
    return models.Sequential([
        layers.RandomFlip("horizontal_and_vertical"),
        layers.RandomRotation(0.15),
        layers.RandomZoom(0.15),
        layers.RandomContrast(0.1),
        layers.RandomTranslation(0.1, 0.1)
    ], name="data_augmentation")

def build_model(num_classes, input_shape=(224, 224, 3)):
    """
    Constructs MobileNetV2 transfer learning model with modern classification head.
    """
    # 1. Base Pre-trained MobileNetV2
    base_model = MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False  # Freeze initially

    # 2. Input and augmentation
    inputs = layers.Input(shape=input_shape, name="input_image")
    aug = build_augmentation_layer()(inputs)
    # MobileNetV2 expects inputs in [-1, 1]
    rescaled = layers.Rescaling(scale=1./127.5, offset=-1)(aug)

    # 3. Backbone feature extractor
    features = base_model(rescaled, training=False)

    # 4. Custom classification head
    x = layers.GlobalAveragePooling2D(name="global_avg_pool")(features)
    x = layers.BatchNormalization(name="batch_norm")(x)
    x = layers.Dense(256, activation='relu', name="dense_256")(x)
    x = layers.Dropout(0.4, name="dropout")(x)
    outputs = layers.Dense(num_classes, activation='softmax', name="predictions")(x)

    model = models.Model(inputs=inputs, outputs=outputs, name="AI_Crop_Doctor_MobileNetV2")
    return model, base_model

def train(data_dir, output_model_path="crop_model_v3.keras", epochs_phase1=10, epochs_phase2=15, batch_size=32):
    """
    Executes 2-phase training workflow on processed train, val, and test splits.
    """
    print(f"=== Starting AI Crop Doctor Training ===")
    print(f"Dataset root: {data_dir}")

    train_dir = os.path.join(data_dir, "train")
    val_dir = os.path.join(data_dir, "val")
    test_dir = os.path.join(data_dir, "test")

    if not os.path.exists(train_dir):
        print(f"[Error] Train directory '{train_dir}' not found. Please run prepare_dataset.py first.")
        return

    # Load datasets using image_dataset_from_directory
    train_ds = tf.keras.utils.image_dataset_from_directory(
        train_dir,
        image_size=(224, 224),
        batch_size=batch_size,
        shuffle=True,
        seed=42
    )

    val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir,
        image_size=(224, 224),
        batch_size=batch_size,
        shuffle=False
    )

    class_names = train_ds.class_names
    num_classes = len(class_names)
    print(f"Discovered {num_classes} classes: {class_names}")

    # Optimize dataset pipeline
    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

    # Save class mapping
    class_map_file = os.path.splitext(output_model_path)[0] + "_classes.json"
    with open(class_map_file, "w") as f:
        json.dump(class_names, f, indent=2)
    print(f"Saved class index mapping to: {class_map_file}")

    # Build model
    model, base_model = build_model(num_classes=num_classes)
    model.summary()

    # Callbacks
    cb_early_stop = callbacks.EarlyStopping(
        monitor='val_loss',
        patience=4,
        restore_best_weights=True,
        verbose=1
    )
    cb_checkpoint = callbacks.ModelCheckpoint(
        filepath=output_model_path,
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    )
    cb_lr_reducer = callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.2,
        patience=2,
        min_lr=1e-7,
        verbose=1
    )

    # --- Phase 1: Train Top Classification Head ---
    print("\n--- Phase 1: Training Classification Head (Base Frozen) ---")
    model.compile(
        optimizer=optimizers.Adam(learning_rate=1e-3),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    history_p1 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs_phase1,
        callbacks=[cb_early_stop, cb_checkpoint, cb_lr_reducer]
    )

    # --- Phase 2: Fine-Tuning MobileNetV2 Top Layers ---
    print("\n--- Phase 2: Fine-Tuning MobileNetV2 Backbone ---")
    base_model.trainable = True
    # Freeze the first 100 layers and unfreeze subsequent layers
    for layer in base_model.layers[:100]:
        layer.trainable = False

    model.compile(
        optimizer=optimizers.Adam(learning_rate=1e-5),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )

    history_p2 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs_phase2,
        callbacks=[cb_early_stop, cb_checkpoint, cb_lr_reducer]
    )

    # --- Final Evaluation on Test Set ---
    if os.path.exists(test_dir):
        print("\n--- Final Test Set Evaluation ---")
        test_ds = tf.keras.utils.image_dataset_from_directory(
            test_dir,
            image_size=(224, 224),
            batch_size=batch_size,
            shuffle=False
        )
        test_loss, test_acc = model.evaluate(test_ds)
        print(f"Final Test Accuracy: {test_acc * 100:.2f}% | Test Loss: {test_loss:.4f}")

    print(f"\nModel training completed successfully! Saved to: {output_model_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train AI Crop Doctor MobileNetV2 Model")
    parser.add_argument("--data_dir", type=str, default="dataset/processed", help="Path to processed dataset")
    parser.add_argument("--output_model", type=str, default="crop_model_v3.keras", help="Target model path")
    parser.add_argument("--epochs1", type=int, default=10, help="Epochs for Phase 1 (head training)")
    parser.add_argument("--epochs2", type=int, default=15, help="Epochs for Phase 2 (fine-tuning)")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size")
    args = parser.parse_args()

    train(
        data_dir=args.data_dir,
        output_model_path=args.output_model,
        epochs_phase1=args.epochs1,
        epochs_phase2=args.epochs2,
        batch_size=args.batch_size
    )

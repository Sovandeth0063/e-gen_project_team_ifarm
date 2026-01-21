"""
Train YOLOv8 for Toy Sheep Detection
====================================
Detects and classifies multiple toy sheep (BIG, SMALL) in images using YOLOv8.

Requirements:
- Dataset in YOLO format (images + .txt labels)
- Ultralytics YOLOv8 installed: pip install ultralytics

Directory structure example:
    data/
        images/
            train/
            val/
        labels/
            train/
            val/
    toy_sheep.yaml

The toy_sheep.yaml file should look like:
    path: ./data
    train: images/train
    val: images/val
    nc: 2
    names: ["BIG", "SMALL"]
"""

import os
from ultralytics import YOLO

from hybrid.training.train_model import EPOCHS

# Paths
BASE_DIR = os.path.dirname(__file__)
DATA_YAML = os.path.join(BASE_DIR, "toy_sheep.yaml")  # Update if your yaml is elsewhere
MODELS_DIR = os.path.join(BASE_DIR, "models")
PRETRAINED = "yolov8n.pt"  # Use yolov8n.pt (nano) for speed, or yolov8s.pt for better accuracy


os.makedirs(MODELS_DIR, exist_ok=True)

# Train YOLOv8
def main():
    print("\n==============================")
    print("  YOLOv8 TOY SHEEP DETECTION")
    print("==============================\n")
    print(f"Using dataset config: {DATA_YAML}")
    print(f"Saving models to: {MODELS_DIR}\n")

    model = YOLO(PRETRAINED)
    results = model.train(
            data=DATA_YAML,
            epochs=50,
            imgsz=512,
            batch=4,
            half=True,
            device=0,
            workers=0,
            nms=False,
            project=MODELS_DIR,
            name="yolov8_toy_sheep",
            exist_ok=True
        )



    print("\n Training complete!")
    print(f"Best model saved in: {os.path.join(MODELS_DIR, 'yolov8_toy_sheep')}")
    print("\nNext steps:")
    print("  - Test the model on new images")
    print("  - Use YOLOv8 for inference and visualization")

if __name__ == "__main__":
    main()

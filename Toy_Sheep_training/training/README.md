# Toy Sheep Detection & Classification Training

Train a custom model to detect and classify your toy sheep using YOLOv8n (object detection) or a simple classifier.

## Folder Structure

```
hybrid/training/
├── data/                  # For classifier (images by class)
│   ├── big/
│   └── small/
├── yolo_data/             # For YOLOv8 (object detection)
│   ├── images/
│   │   ├── train/
│   │   └── val/
│   └── labels/
│       ├── train/
│       └── val/
├── models/                # Trained models saved here
├── toy_sheep.yaml         # YOLOv8 dataset config
├── collect_data.py        # Capture images from webcam
├── convert_to_yolo_format.py # Convert classifier data to YOLO format
├── train_model.py         # Train the classifier
├── train_yolov8_toy_sheep.py # Train YOLOv8n detector
└── README.md              # This file
```

## Step 1: Collect Training Data

Run the data collection script to capture images of your toy sheep (for both classifier and YOLO):

```bash
cd E:\E-gen
.\env\Scripts\Activate.ps1
python hybrid/training/collect_data.py
```

**Controls:**

- `1` = Save image as BIG sheep
- `2` = Save image as SMALL sheep
- `q` = Quit

**Tips:**

- Capture 50-100 images per class
- Vary the angle, distance, and lighting
- Include partial views and different backgrounds

## Step 2A: Train the Classifier (Simple)

```bash
python hybrid/training/train_model.py
```

This will:

1. Load images from `data/big/` and `data/small/`
2. Train a CNN classifier
3. Save the model to `models/toy_sheep_classifier.keras`
4. Export to TFLite for Raspberry Pi

## Step 2B: Train YOLOv8n (Object Detection)

1. Make sure your YOLO data is in `yolo_data/images/` and `yolo_data/labels/` (train/val split).
2. Check that `toy_sheep.yaml` exists and points to the correct folders.
3. Install Ultralytics YOLO:
   ```bash
   pip install ultralytics
   ```
4. Run the YOLOv8n training script:
   ```bash
   python hybrid/training/train_yolov8_toy_sheep.py
   ```
5. The best model will be saved in `models/yolov8_toy_sheep/`.

## Step 3: Use the Trained Model

The trained model (classifier or YOLOv8) will be automatically used by the hybrid sorter.

## Model Architectures

- **Classifier**: MobileNetV2 (lightweight, good for Pi)
  - Input: 224x224 RGB images
  - Output: 2 classes (big, small)
  - Export: Keras + TFLite (quantized for Pi)
- **YOLOv8n**: Object detection (bounding boxes + class)
  - Input: 640x640 images (default)
  - Output: Bounding boxes + class (BIG, SMALL)
  - Export: PyTorch/ONNX/TFLite (optional)

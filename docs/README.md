# Sheep Classification IoT System

A computer vision system for detecting and classifying sheep by size (big/small) using YOLO + MobileNetV2.

## 📁 Project Structure

```
E-gen/
│
├── src/                          # 🎯 MAIN SYSTEM CODE
│   ├── classify_sheep_ml.py      # ✅ Main system (uses trained ML classifier)
│   ├── classify_sheep_extended_v2.py  # Alternative (area-based classification)
│   └── sort.py                   # SORT tracker algorithm
│
├── Models/                       # 🧠 TRAINED MODELS
│   ├── yolo11m.pt               # YOLO detection model
│   ├── sheep_classifier.tflite  # MobileNetV2 size classifier
│   └── sheep_classifier.keras/  # Keras model format
│
├── assets/                       # 📦 ASSETS
│   ├── videos/                  # Test videos (sheep.MP4, sheep2.MP4, etc.)
│   ├── masks/                   # ROI masks (Mask1-4.png)
│   ├── datasets/                # Training datasets
│   │   ├── Areial_sheep/
│   │   ├── Goat&Sheep-FaceDetection/
│   │   ├── Sheep Breeds Dataset/
│   │   └── standard_data/
│   └── images/                  # Test images
│
├── training/                     # 🏋️ TRAINING SCRIPTS (placeholder)
│
├── method2/                      # 📚 REFERENCE IMPLEMENTATION
│   ├── training/                # Model training scripts
│   │   ├── train_classifier.py  # Train MobileNetV2 classifier
│   │   ├── train_object_detector.py
│   │   └── quantize_models.py
│   ├── models/                  # Trained models from method2
│   └── dataset_preparation/     # Data preparation scripts
│
├── utils/                        # 🔧 UTILITY SCRIPTS
│   └── convertion.py            # XML to YOLO format converter
│
├── tests/                        # 🧪 TEST SCRIPTS
│   └── Test.py                  # Single image testing
│
├── docs/                         # 📖 DOCUMENTATION
│   └── SYSTEM_ARCHITECTURE.md   # System architecture diagram
│
├── archive/                      # 🗄️ OLD/DEPRECATED FILES
│   ├── classify_sheep.py        # Original version
│   ├── classify_sheep_extended.py
│   └── main.py
│
└── env/                          # Python virtual environment
```

## 🚀 Quick Start

### 1. Activate Environment

```bash
.\env\Scripts\Activate.ps1
```

### 2. Run Main System (Recommended)

```bash
cd src
python classify_sheep_ml.py
```

### 3. Controls

- `q` - Quit
- `1` - Freeze/unfreeze frame

## 🐑 Classification Methods

| File                            | Method                      | Accuracy  |
| ------------------------------- | --------------------------- | --------- |
| `classify_sheep_ml.py`          | MobileNetV2 (trained model) | ✅ High   |
| `classify_sheep_extended_v2.py` | Bounding box area           | ⚠️ Medium |

## 📊 System Architecture

See [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) for detailed architecture diagrams.

## 🔧 Configuration

Edit the configuration section in `src/classify_sheep_ml.py`:

```python
# Model paths
YOLO_MODEL_PATH = "../Models/yolo11m.pt"
CLASSIFIER_MODEL_PATH = "../Models/sheep_classifier.tflite"

# Video source
VIDEO_PATH = "../assets/videos/sheep4.MOV"
MASK_PATH = "../assets/masks/Mask4.png"

# Thresholds
CONFIDENCE_THRESHOLD = 0.5
```

## 🎯 For IoT Deployment

1. Use quantized model: `sheep_classifier_quant.tflite`
2. Use smaller YOLO: `yolo11n.pt`
3. Export to TFLite format
4. See `docs/SYSTEM_ARCHITECTURE.md` for hardware recommendations

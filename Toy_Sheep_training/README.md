# Hybrid Sheep Sorting System

A more reliable sheep sorting system that combines:

1. **YOLO ML Detection** - Detects only sheep (filters out non-sheep objects)
2. **Color/Brightness Classification** - Classifies sheep as BIG (light) or SMALL (dark)
3. **Area-based fallback** - Uses size as additional signal

## Why Hybrid?

| Method     | Pros               | Cons                          |
| ---------- | ------------------ | ----------------------------- |
| Color Only | Simple             | Detects ANY light/dark object |
| YOLO Only  | Accurate detection | Doesn't classify size         |
| **Hybrid** | **Best of both**   | Requires more processing      |

## How It Works

```
Camera Frame
     │
     ▼
┌─────────────────────┐
│  YOLO Detection     │  ← Only detects SHEEP (filters non-sheep)
│  (sheep class=18)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  For each sheep:    │
│  Analyze brightness │  ← Measures average brightness of ROI
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
Bright > 140   Bright < 140
    │             │
    ▼             ▼
 BIG SHEEP    SMALL SHEEP
 (Light)       (Dark)
    │             │
    ▼             ▼
 Door 1        Door 2
```

## Your Sheep Configuration

| Sheep  | Skin Color | Expected Brightness | Classification |
| ------ | ---------- | ------------------- | -------------- |
| Big #1 | White      | ~180-220            | BIG            |
| Big #2 | Milk/Cream | ~160-190            | BIG            |
| Small  | Dark       | ~60-120             | SMALL          |

## Usage

```bash
cd E:\E-gen
.\env\Scripts\Activate.ps1
python hybrid/hybrid_sheep_sorter.py
```

## Controls

| Key | Action                         |
| --- | ------------------------------ |
| `q` | Quit                           |
| `c` | Cycle mode (color/area/hybrid) |
| `+` | Increase brightness threshold  |
| `-` | Decrease brightness threshold  |
| `b` | Test big door                  |
| `s` | Test small door                |

## Configuration

Edit `hybrid_sheep_sorter.py` to adjust:

```python
# Camera
VIDEO_PATH = 1  # 0=main camera, 1=USB webcam

# Classification
BRIGHTNESS_THRESHOLD = 140  # Adjust based on your lighting

# Model
YOLO_MODEL_PATH = "../Models/yolo11m.pt"
CONFIDENCE_THRESHOLD = 0.3
```

## Requirements

- Python 3.8+
- OpenCV (`pip install opencv-python`)
- Ultralytics YOLO (`pip install ultralytics`)
- NumPy (`pip install numpy`)

## Tuning Tips

1. **If BIG sheep detected as SMALL**: Lower `BRIGHTNESS_THRESHOLD` (e.g., 120)
2. **If SMALL sheep detected as BIG**: Raise `BRIGHTNESS_THRESHOLD` (e.g., 160)
3. **If non-sheep objects detected**: Check YOLO confidence or class filter
4. **For real-time tuning**: Use `+` and `-` keys while running

# Sheep Classification IoT System Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          SHEEP CLASSIFICATION IoT SYSTEM                        │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              1. INPUT LAYER                                     │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│    ┌──────────────┐         ┌──────────────┐         ┌──────────────┐          │
│    │   Camera     │         │   Camera     │         │   Camera     │          │
│    │  (Entry 1)   │         │  (Entry 2)   │         │  (Entry N)   │          │
│    │  OV2640/     │         │  OV2640/     │         │  OV2640/     │          │
│    │  OV5640      │         │  OV5640      │         │  OV5640      │          │
│    └──────┬───────┘         └──────┬───────┘         └──────┬───────┘          │
│           │                        │                        │                   │
│           ▼                        ▼                        ▼                   │
│    ┌──────────────┐         ┌──────────────┐         ┌──────────────┐          │
│    │ ESP32-CAM /  │         │ ESP32-CAM /  │         │ ESP32-CAM /  │          │
│    │ Raspberry Pi │         │ Raspberry Pi │         │ Raspberry Pi │          │
│    │    Pico W    │         │    Pico W    │         │    Pico W    │          │
│    └──────┬───────┘         └──────┬───────┘         └──────┬───────┘          │
│           │                        │                        │                   │
└───────────┼────────────────────────┼────────────────────────┼───────────────────┘
            │                        │                        │
            └────────────────────────┼────────────────────────┘
                                     │ WiFi/LoRa
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         2. EDGE PROCESSING LAYER                                │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│    ┌─────────────────────────────────────────────────────────────────────┐     │
│    │                    EDGE DEVICE (Raspberry Pi 4/5)                   │     │
│    │                    or NVIDIA Jetson Nano                            │     │
│    ├─────────────────────────────────────────────────────────────────────┤     │
│    │                                                                     │     │
│    │  ┌───────────────────────────────────────────────────────────┐    │     │
│    │  │              ML INFERENCE PIPELINE                         │    │     │
│    │  │                                                            │    │     │
│    │  │   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐   │    │     │
│    │  │   │   Frame     │    │   YOLO      │    │   ROI       │   │    │     │
│    │  │   │   Capture   │───▶│  Detection  │───▶│  Extraction │   │    │     │
│    │  │   │   & Resize  │    │  (Sheep)    │    │  (Crop)     │   │    │     │
│    │  │   └─────────────┘    └─────────────┘    └──────┬──────┘   │    │     │
│    │  │                                                 │          │    │     │
│    │  │                                                 ▼          │    │     │
│    │  │   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐   │    │     │
│    │  │   │   Output    │◀───│   Classify  │◀───│ MobileNetV2 │   │    │     │
│    │  │   │  (Big/Small)│    │   Result    │    │ Classifier  │   │    │     │
│    │  │   └─────────────┘    └─────────────┘    └─────────────┘   │    │     │
│    │  │                                                            │    │     │
│    │  └───────────────────────────────────────────────────────────┘    │     │
│    │                                                                     │     │
│    │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐    │     │
│    │  │  SORT Tracker   │  │  Count Manager  │  │  MQTT Client    │    │     │
│    │  │  (Multi-Object) │  │  (Big/Small)    │  │  (Publish Data) │    │     │
│    │  └─────────────────┘  └─────────────────┘  └────────┬────────┘    │     │
│    │                                                      │             │     │
│    └──────────────────────────────────────────────────────┼─────────────┘     │
│                                                           │                    │
└───────────────────────────────────────────────────────────┼────────────────────┘
                                                            │ MQTT/HTTP
                                                            ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          3. COMMUNICATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│    ┌─────────────────────────────────────────────────────────────────────┐     │
│    │                       MQTT BROKER                                    │     │
│    │                    (Mosquitto / AWS IoT)                            │     │
│    │                                                                      │     │
│    │    Topics:                                                           │     │
│    │    ├── sheep/detection      → {id, size, timestamp, confidence}     │     │
│    │    ├── sheep/count/big      → {total: N}                            │     │
│    │    ├── sheep/count/small    → {total: N}                            │     │
│    │    ├── gate/control         → {action: open/close, gate_id}         │     │
│    │    └── system/status        → {health, uptime, fps}                 │     │
│    │                                                                      │     │
│    └─────────────────────────────────────────────────────────────────────┘     │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
                                     │
            ┌────────────────────────┼────────────────────────┐
            │                        │                        │
            ▼                        ▼                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           4. ACTUATOR LAYER                                     │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│    ┌──────────────┐         ┌──────────────┐         ┌──────────────┐          │
│    │  Gate        │         │  Gate        │         │  LED/Alarm   │          │
│    │  Controller  │         │  Controller  │         │  Controller  │          │
│    │  (ESP32)     │         │  (ESP32)     │         │  (ESP8266)   │          │
│    │              │         │              │         │              │          │
│    │ ┌──────────┐ │         │ ┌──────────┐ │         │ ┌──────────┐ │          │
│    │ │  Servo/  │ │         │ │  Servo/  │ │         │ │  Status  │ │          │
│    │ │ Solenoid │ │         │ │ Solenoid │ │         │ │   LEDs   │ │          │
│    │ └──────────┘ │         │ └──────────┘ │         │ └──────────┘ │          │
│    │      │       │         │      │       │         │      │       │          │
│    │      ▼       │         │      ▼       │         │      ▼       │          │
│    │ ┌──────────┐ │         │ ┌──────────┐ │         │ ┌──────────┐ │          │
│    │ │   BIG    │ │         │ │  SMALL   │ │         │ │ Buzzer/  │ │          │
│    │ │  SHEEP   │ │         │ │  SHEEP   │ │         │ │ Display  │ │          │
│    │ │   PEN    │ │         │ │   PEN    │ │         │ │          │ │          │
│    │ └──────────┘ │         │ └──────────┘ │         │ └──────────┘ │          │
│    └──────────────┘         └──────────────┘         └──────────────┘          │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           5. CLOUD/DASHBOARD LAYER                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│    ┌─────────────────────────────────────────────────────────────────────┐     │
│    │                          CLOUD BACKEND                              │     │
│    │                     (AWS / Azure / Firebase)                        │     │
│    │                                                                      │     │
│    │    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐           │     │
│    │    │  Time-Series│    │   REST API  │    │   ML Model  │           │     │
│    │    │   Database  │    │   Server    │    │   Updates   │           │     │
│    │    │ (InfluxDB)  │    │  (FastAPI)  │    │   (OTA)     │           │     │
│    │    └─────────────┘    └─────────────┘    └─────────────┘           │     │
│    │                                                                      │     │
│    └─────────────────────────────────────────────────────────────────────┘     │
│                                                                                 │
│    ┌─────────────────────────────────────────────────────────────────────┐     │
│    │                        WEB DASHBOARD                                │     │
│    │                    (React / Grafana)                                │     │
│    │                                                                      │     │
│    │    ┌─────────────────────────────────────────────────────────┐     │     │
│    │    │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │     │     │
│    │    │  │ Live    │  │ Count   │  │ History │  │ Alerts  │   │     │     │
│    │    │  │ Camera  │  │ Display │  │ Charts  │  │ Panel   │   │     │     │
│    │    │  │ Feed    │  │ Big:15  │  │         │  │         │   │     │     │
│    │    │  │         │  │ Small:23│  │ 📈      │  │ ⚠️      │   │     │     │
│    │    │  └─────────┘  └─────────┘  └─────────┘  └─────────┘   │     │     │
│    │    └─────────────────────────────────────────────────────────┘     │     │
│    │                                                                      │     │
│    └─────────────────────────────────────────────────────────────────────┘     │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              DATA FLOW                                          │
└─────────────────────────────────────────────────────────────────────────────────┘

    Camera Frame                    Detection                   Classification
         │                              │                              │
         ▼                              ▼                              ▼
    ┌─────────┐                   ┌───────────┐                  ┌───────────┐
    │  RGB    │                   │  Bounding │                  │   Size    │
    │  Frame  │──────────────────▶│   Boxes   │─────────────────▶│  Label    │
    │ 640x480 │                   │  [x,y,w,h]│                  │ big/small │
    └─────────┘                   └───────────┘                  └───────────┘
         │                              │                              │
         │         YOLO11n              │      MobileNetV2             │
         │         TFLite               │        TFLite                │
         │        (~5-10MB)             │       (~3-5MB)               │
         │                              │                              │
         ▼                              ▼                              ▼
    ┌─────────┐                   ┌───────────┐                  ┌───────────┐
    │ Preproc │                   │   SORT    │                  │   Count   │
    │ Resize  │                   │  Tracker  │                  │  Update   │
    │ 640x640 │                   │  ID Assign│                  │ Publish   │
    └─────────┘                   └───────────┘                  └───────────┘
                                        │                              │
                                        │                              │
                                        ▼                              ▼
                                  ┌───────────┐                  ┌───────────┐
                                  │  Tracked  │                  │   MQTT    │
                                  │   Sheep   │                  │  Message  │
                                  │ ID + Size │                  │  Broker   │
                                  └───────────┘                  └───────────┘
```

---

## Model Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          ML MODEL PIPELINE                                      │
└─────────────────────────────────────────────────────────────────────────────────┘

    ┌──────────────────────────────────────────────────────────────────────────┐
    │                        TRAINING PHASE (PC/Cloud)                         │
    ├──────────────────────────────────────────────────────────────────────────┤
    │                                                                          │
    │   Dataset                    Training                    Export          │
    │      │                          │                          │             │
    │      ▼                          ▼                          ▼             │
    │  ┌─────────┐              ┌─────────┐              ┌─────────────┐       │
    │  │ Images  │              │ YOLOv11 │              │   .tflite   │       │
    │  │ + Anno  │─────────────▶│ Training│─────────────▶│   Quantized │       │
    │  │ tations │              │         │              │   (~5-8MB)  │       │
    │  └─────────┘              └─────────┘              └─────────────┘       │
    │                                                                          │
    │  ┌─────────┐              ┌─────────┐              ┌─────────────┐       │
    │  │ Cropped │              │MobileNet│              │   .tflite   │       │
    │  │big/small│─────────────▶│   V2    │─────────────▶│   Quantized │       │
    │  │ images  │              │ Training│              │   (~3-5MB)  │       │
    │  └─────────┘              └─────────┘              └─────────────┘       │
    │                                                                          │
    └──────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │  Deploy
                                      ▼
    ┌──────────────────────────────────────────────────────────────────────────┐
    │                       INFERENCE PHASE (Edge Device)                      │
    ├──────────────────────────────────────────────────────────────────────────┤
    │                                                                          │
    │   Input Frame                                                            │
    │        │                                                                 │
    │        ▼                                                                 │
    │   ┌─────────────────────────────────────────────────────────┐           │
    │   │  Stage 1: Object Detection (YOLO11n-TFLite)             │           │
    │   │  ────────────────────────────────────────────           │           │
    │   │  • Input:  640x640x3 RGB image                          │           │
    │   │  • Output: Bounding boxes [x, y, w, h, conf, class]     │           │
    │   │  • Filter: class == "sheep" AND conf > 0.5              │           │
    │   │  • Latency: ~30-50ms (Raspberry Pi 4)                   │           │
    │   └─────────────────────────────────────────────────────────┘           │
    │        │                                                                 │
    │        │  For each detected sheep                                        │
    │        ▼                                                                 │
    │   ┌─────────────────────────────────────────────────────────┐           │
    │   │  Stage 2: Size Classification (MobileNetV2-TFLite)      │           │
    │   │  ──────────────────────────────────────────────────     │           │
    │   │  • Input:  224x224x3 cropped sheep ROI                  │           │
    │   │  • Output: [big_sheep: 0.85, small_sheep: 0.15]         │           │
    │   │  • Decision: argmax(output) → "big" or "small"          │           │
    │   │  • Latency: ~10-20ms per crop (Raspberry Pi 4)          │           │
    │   └─────────────────────────────────────────────────────────┘           │
    │        │                                                                 │
    │        ▼                                                                 │
    │   ┌─────────────────────────────────────────────────────────┐           │
    │   │  Stage 3: Object Tracking (SORT Algorithm)              │           │
    │   │  ──────────────────────────────────────────             │           │
    │   │  • Assigns unique ID to each sheep                      │           │
    │   │  • Tracks across frames using Kalman Filter + IOU       │           │
    │   │  • Prevents double counting when sheep crosses line     │           │
    │   │  • Latency: ~1-2ms                                      │           │
    │   └─────────────────────────────────────────────────────────┘           │
    │                                                                          │
    └──────────────────────────────────────────────────────────────────────────┘
```

---

## Hardware Recommendations

### Option A: Low-Cost IoT Setup (~$50-100)

```
┌────────────────────────────────────────────────────┐
│  LOW-COST OPTION                                   │
├────────────────────────────────────────────────────┤
│                                                    │
│  • ESP32-CAM ($10-15)                              │
│    - Built-in camera + WiFi                        │
│    - Stream to edge device                         │
│    - NOT for running ML locally                    │
│                                                    │
│  • Raspberry Pi 4 4GB ($55-75)                     │
│    - Run YOLO + Classifier                         │
│    - ~5-10 FPS inference                           │
│    - Connect via USB camera or network stream      │
│                                                    │
│  • ESP32 for Gate Control ($5-10)                  │
│    - Subscribe to MQTT                             │
│    - Control servo/solenoid                        │
│                                                    │
└────────────────────────────────────────────────────┘
```

### Option B: High-Performance Setup (~$150-300)

```
┌────────────────────────────────────────────────────┐
│  HIGH-PERFORMANCE OPTION                           │
├────────────────────────────────────────────────────┤
│                                                    │
│  • NVIDIA Jetson Nano ($99-149)                    │
│    - GPU acceleration                              │
│    - ~15-30 FPS inference                          │
│    - Can run multiple cameras                      │
│                                                    │
│  • USB Camera (Logitech C920) ($50-80)             │
│    - 1080p @ 30fps                                 │
│    - Better image quality                          │
│                                                    │
│  • ESP32 for Gate Control ($5-10)                  │
│    - Same as low-cost option                       │
│                                                    │
└────────────────────────────────────────────────────┘
```

---

## Recommended Code Architecture

```
sheep_classification_iot/
│
├── models/
│   ├── yolo11n_sheep.tflite          # Detection model (quantized)
│   ├── sheep_classifier_quant.tflite # Classification model (quantized)
│   └── model_config.yaml             # Model parameters
│
├── src/
│   ├── __init__.py
│   ├── detector.py                   # YOLO detection wrapper
│   ├── classifier.py                 # MobileNetV2 classification wrapper
│   ├── tracker.py                    # SORT tracker implementation
│   ├── pipeline.py                   # Main inference pipeline
│   ├── mqtt_client.py                # MQTT communication
│   └── gate_controller.py            # Gate control logic
│
├── config/
│   ├── camera_config.yaml            # Camera settings
│   ├── mqtt_config.yaml              # Broker settings
│   └── thresholds.yaml               # Detection/classification thresholds
│
├── edge_device/
│   ├── main.py                       # Main entry point (Raspberry Pi)
│   └── requirements.txt              # Python dependencies
│
├── actuators/
│   └── esp32_gate/
│       └── main.ino                  # Arduino code for gate control
│
├── dashboard/
│   ├── app.py                        # Flask/FastAPI backend
│   └── templates/
│       └── index.html                # Web dashboard
│
├── training/
│   ├── train_detector.py             # YOLO training script
│   ├── train_classifier.py           # MobileNetV2 training
│   ├── export_tflite.py              # Model export + quantization
│   └── datasets/
│       ├── detection/                # YOLO format dataset
│       └── classification/           # big_sheep/ small_sheep/
│
└── tests/
    ├── test_detector.py
    ├── test_classifier.py
    └── test_pipeline.py
```

---

## Key Recommendations Summary

| Category            | Current           | Recommended                                     |
| ------------------- | ----------------- | ----------------------------------------------- |
| **Detection Model** | YOLO11m (~50MB)   | YOLO11n-TFLite (~5-8MB)                         |
| **Classification**  | Bounding box area | MobileNetV2 classifier (you already have this!) |
| **Size Logic**      | Pixel threshold   | ML-based classification                         |
| **Deployment**      | PC with CUDA      | Raspberry Pi 4 / Jetson Nano                    |
| **Communication**   | None              | MQTT for real-time IoT                          |
| **Tracking**        | SORT (Good)       | SORT (keep it!)                                 |

---

## Next Steps

1. **Fix the bug** in `classify_sheep_extended.py` line 125
2. **Integrate your trained classifier** instead of using area threshold
3. **Export YOLO to TFLite** for edge deployment
4. **Add MQTT communication** for IoT integration
5. **Test on target hardware** (Raspberry Pi / Jetson)

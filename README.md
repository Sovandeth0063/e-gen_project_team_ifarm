# 🐑 E-Gen Smart Sheep Sorter: Edge IoT Computer Vision System

An end-to-end Edge IoT computer vision system designed to automate sheep sorting by size (Big vs. Small) using custom-trained YOLOv8 object detection, SORT multi-object tracking, Raspberry Pi GPIO actuation, and SQLite logging.

This project is designed to run efficiently on low-power edge hardware (such as a Raspberry Pi 4/5) using ONNX Runtime optimizations, and supports fallback PC simulation modes for offline development.

---

## 🚀 Key Features

* **Real-time Detection & Classification**: Uses a custom-trained **YOLOv8** model to detect sheep and classify their size in real time.
* **Robust Multi-Object Tracking**: Integrates the **SORT (Simple Online and Realtime Tracking)** algorithm to maintain consistent sheep IDs across frames, avoiding double-counting and tracking failures.
* **Low-Latency Edge Engine**: Optimized ONNX Runtime inference pipeline with custom post-processing and Non-Maximum Suppression (NMS) tailored for low-resource hardware like the Raspberry Pi.
* **Hardware Actuation**: Implements door servo controller logic (`RPi.GPIO`) that automatically opens gates for sorting based on size classification.
* **Manual & Emergency Overrides**: Built-in keyboard controls for manual door operations and emergency locking/unlocking.
* **Event Logging Database**: Automatic SQL logging of tracking data, bounding boxes, detection confidences, and gate actions to an SQLite database. Includes a built-in CLI viewer dashboard.
* **Comprehensive Training Pipeline**: Integrated scripts for capturing camera data, labeling/formatting datasets, and training custom YOLO models.

---

## 📁 Repository Directory Structure

```text
E-gen/
│
├── src/                            # MAIN RUNTIME SYSTEM
│   ├── sheep_sorter_complete.py    # Main program (Supports PC Simulation & Pi Hardware modes)
│   ├── sort.py                     # SORT Multi-Object Tracker engine
│   └── view_sheep_db.py            # SQLite database CLI viewer dashboard
│
├── ifarm/                          # EDGE HARDWARE DEPLOYMENT
│   ├── sheep_sheep.py              # Edge optimized program (supports ONNX Runtime & PyTorch)
│   ├── sort.py                     # SORT Tracker engine
│   ├── best.pt                     # YOLOv8 PyTorch weight model
│   └── best.onnx                   # YOLOv8 ONNX optimized model (Input shape: [1, 3, 512, 512])
│
├── Models/                         # GENERAL PRE-TRAINED MODELS
│   └── yolo11m.pt                  # Pre-trained YOLOv11 Medium model for testing
│
├── Toy_Sheep_training/             # TRAINING PIPELINE
│   ├── training/                   # Datasets, collection and training scripts
│   │   ├── collect_data.py         # Capture webcam images for custom training
│   │   ├── prepare_yolo_toy_sheep.py# Organize and format data into YOLO format
│   │   ├── train_yolo11s_toy_sheep.py# PyTorch training script
│   │   ├── test_yolo.py            # Local model testing script
│   │   └── toy_sheep.yaml          # YOLO dataset configuration file
│   └── README.md                   # Detailed training setup guide
│
├── docs/                           # TECHNICAL DOCUMENTATION
│   ├── SYSTEM_ARCHITECTURE.md     # Detailed ASCII layer diagrams and communication protocols
│   ├── toysheep.md                 # Hardware shopping list, physical building guide & step-by-step setup
│   └── PROTOTYPE_ARCHITECTURE.md   # Beginner-friendly prototype walkthrough
│
├── Pi-pinout.jpg                   # Raspberry Pi GPIO Pinout cheat sheet
├── EGEN-Documentation.docx         # Full project competition documentation
├── sheep_sorting_data.db           # SQLite database for event log records
├── .gitignore                      # Git configuration
└── README.md                       # This file (Project Showcase)
```

---

## 🛠️ System Architecture

The project implements a 5-layer IoT architecture designed for edge independence and reliable control. See [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) for full protocol specs.

```text
 ┌─────────────────────────────────────────────────────────────┐
 │                         1. INPUT LAYER                      │
 │    [USB Webcam]  ──(Raw Frames)──►  [ESP32-CAM / Pi Camera] │
 └──────────────────────────────┬──────────────────────────────┘
                                │ USB/CSI Bus
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                    2. EDGE PROCESSING LAYER                 │
 │  ┌───────────────────────────────────────────────────────┐  │
 │  │             Edge Device (Raspberry Pi 4/5)            │  │
 │  ├───────────────────────────────────────────────────────┤  │
 │  │  • ONNX Runtime Inference Pipeline (YOLOv8)           │  │
 │  │  • SORT Multi-Object Tracker Engine                   │  │
 │  │  • Decision Logic (Size sorting gate assignment)       │  │
 │  │  • SQL Logging Interface & GPIO PWM Controller        │  │
 │  └───────────────────────────┬───────────────────────────┘  │
 └──────────────────────────────┼──────────────────────────────┘
                                │ BCM GPIO Bus / SQLite Driver
                                ▼
 ┌──────────────────────────────┴──────────────────────────────┐
 │                      3. ACTUATOR & STORAGE                  │
 │    ┌───────────────────────────┐   ┌───────────────────┐    │
 │    │       Servo Motors        │   │    SQLite DB      │    │
 │    │  • GPIO 17: Big Gate SG90 │   │ • sheep_events    │    │
 │    │  • GPIO 27: Small SG90    │   │ • Event Logs      │    │
 │    └───────────────────────────┘   └───────────────────┘    │
 └─────────────────────────────────────────────────────────────┘
```

---

## 🔌 Hardware Wiring & Pinout

For deployment on a Raspberry Pi, wire the SG90 micro servo motors according to the following layout. More details can be found in the [Hardware Setup Guide](docs/toysheep.md).

* **Big Gate Servo**: BCM Pin 17 (Physical Pin 11)
* **Small Gate Servo**: BCM Pin 27 (Physical Pin 13)
* **Power (VCC)**: 5V (Physical Pin 2)
* **Ground (GND)**: Ground (Physical Pin 6)

```text
                        Raspberry Pi GPIO Pinout
                        ┌────────────────────────┐
                 5V ───►│ (Pin 2)  5V   ●  ●  5V │
                GND ───►│ (Pin 6)  GND  ●  ●  GP2│
                        │ ...                    │
    Servo 1 Signal ───►│ (Pin 11) GP17 ●  ●  GP18│ (BIG DOOR)
    Servo 2 Signal ───►│ (Pin 13) GP27 ●  ●  GND │ (SMALL DOOR)
                        └────────────────────────┘
```

---

## ⚙️ Software Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.8 to 3.11 installed. It is highly recommended to use the provided virtual environment (`env`).

### 2. Virtual Environment Setup
Activate the pre-configured virtual environment or create a new one:

```bash
# Clone the repository
git clone https://github.com/Sovandeth0063/e-gen_project_team_ifarm.git
cd e-gen_project_team_ifarm

# Activate the existing environment (Windows Powershell)
.\env\Scripts\Activate.ps1

# Or activate on Linux/macOS
source env/bin/activate
```

### 3. Install Dependencies (If setting up a fresh environment)
```bash
pip install -r requirements.txt
# Core requirements:
# opencv-python numpy ultralytics onnxruntime RPi.GPIO tabulate
```

---

## 💻 Running the System

### A. Run Main Sorter (PC Simulation Mode or Raspberry Pi PyTorch)
By default, if the program is run on a standard computer, it mocks the `RPi.GPIO` library and runs in **PC Simulation Mode** (no hardware needed; displays visual simulation logs).

```bash
cd src
python sheep_sorter_complete.py
```

#### Keyboard Overrides:
* `q`: Quit the application.
* `b`: Manually trigger BIG sheep door (opens for 3 seconds).
* `s`: Manually trigger SMALL sheep door (opens for 3 seconds).
* `E`: **Emergency Mode**: Force BIG door open permanently.
* `e`: **Emergency Mode**: Force SMALL door open permanently.
* `c`: **Emergency Mode**: Force all doors closed immediately.

---

### B. Run Optimized Edge Program (`ifarm/`)
The `ifarm/` deployment script is optimized specifically for edge devices, supporting **ONNX Runtime** which reduces latency by up to 5x on Raspberry Pi.

```bash
cd ifarm
python sheep_sheep.py
```

*Note: You can configure `HEADLESS_MODE = True` at the top of [ifarm/sheep_sheep.py](file:///g:/Studying/File-2025/Competition/E-gen/ifarm/sheep_sheep.py) to run the script in a remote terminal session without an X11 server output.*

---

## 📊 Database Viewer Dashboard

The system automatically logs each sorting event to a SQLite database (`sheep_sorting_data.db`). A CLI database dashboard is provided to inspect logs.

Run the database viewer:
```bash
cd src
python view_sheep_db.py
```

### Viewer Capabilities:
1. **View Today's Table**: Shows all sheep sorted today, including precise timestamps, tracking IDs, bounding boxes, sizes, confidences, and corresponding door actions.
2. **View Last 7 Days**: Fetches and renders historical records from the past week.
3. **View Year-to-Date (YTD)**: Queries full annual records.
4. **Clean Logs**: Clean records older than 30 days to free up SD card space.

```text
+---------------------+------------+------------+--------------+----------+----------+----------+----------+--------------+----------+----------+-------------------+
| Timestamp           |   Track ID | Class ID   | Class Name   |   BBox X |   BBox Y |   BBox W |   BBox H |   Confidence | Center X | Center Y | Door Action       |
+=====================+============+============+==============+==========+==========+==========+==========+==============+==========+==========+===================+
| 2026-07-10 20:10:04 |          1 | BIG        | BIG          |      142 |      105 |      212 |      185 |         0.88 |      248 |      197 | BIG_DOOR_OPEN     |
+---------------------+------------+------------+--------------+----------+----------+----------+----------+--------------+----------+----------+-------------------+
| 2026-07-10 20:11:15 |          2 | SMALL      | SMALL        |      205 |      140 |      110 |       95 |         0.92 |      260 |      187 | SMALL_DOOR_OPEN   |
+---------------------+------------+------------+--------------+----------+----------+----------+----------+--------------+----------+----------+-------------------+
```

---

## ⚖️ Model Training Pipeline

You can collect your own training data and retrain the models:

1. **Collect Images**: Run the collection utility to capture custom webcam photos of your toy/real sheep.
   ```bash
   python Toy_Sheep_training/training/collect_data.py
   ```
2. **Format Dataset**: Automate class partitioning and directory configuration into the YOLO training format.
   ```bash
   python Toy_Sheep_training/training/prepare_yolo_toy_sheep.py
   ```
3. **Train Model**: Run training with PyTorch using the configuration in `toy_sheep.yaml`.
   ```bash
   python Toy_Sheep_training/training/train_yolo11s_toy_sheep.py
   ```
4. **Export ONNX**: Export your trained `.pt` model using the Ultralytics exporter:
   ```bash
   yolo export model=runs/detect/train/weights/best.pt format=onnx imgsz=512
   ```
   Move the exported `best.onnx` to the `ifarm/` folder for immediate optimized edge deployment.

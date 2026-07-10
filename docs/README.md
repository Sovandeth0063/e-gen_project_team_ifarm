# E-Gen Sheep Classification System Documentation

This directory contains technical guides and architectural specifications for the Sheep Classification and Sorting IoT system.

## 📄 Available Documents

1. **[SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md)**: Details the 5-layer IoT architecture, network communication protocol specs (MQTT topics and payloads), database models, and the edge machine learning model pipeline.
2. **[toysheep.md](toysheep.md)**: Hardware shopping lists, 3D structure/walkway fabrication guide, wiring diagrams, Raspberry Pi operating system setups, and sg90 servo calibration instructions.
3. **[PROTOTYPE_ARCHITECTURE.md](PROTOTYPE_ARCHITECTURE.md)**: Beginner-friendly overview of how the system interacts with toy sheep to sort them by color or size, along with simple checklists.

---

## 📁 Updated Project Structure

If you are looking for the main system runtime and code scripts, please refer to the root folders:

```text
E-gen/
│
├── src/                            # MAIN RUNTIME SYSTEM
│   ├── sheep_sorter_complete.py    # Main program (PC Simulation & Pi Hardware modes)
│   ├── sort.py                     # SORT Multi-Object Tracker engine
│   └── view_sheep_db.py            # SQLite database CLI viewer dashboard
│
├── ifarm/                          # EDGE HARDWARE DEPLOYMENT
│   ├── sheep_sheep.py              # Edge optimized program (supports ONNX Runtime & PyTorch)
│   ├── sort.py                     # SORT Tracker engine
│   ├── best.pt                     # YOLOv8 PyTorch weight model
│   └── best.onnx                   # YOLOv8 ONNX optimized model
│
├── Toy_Sheep_training/             # TRAINING PIPELINE
│   ├── training/                   # Datasets, collection and training scripts
│   └── README.md                   # Detailed training setup guide
│
└── docs/                           # TECHNICAL DOCUMENTATION (This Folder)
```

For full setup, installation, and deployment instructions, please refer to the primary **[README.md](../README.md)** file in the root directory.

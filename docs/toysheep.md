# 🐑 Toy Sheep Sorting System - Setup Guide

A complete guide to build a prototype sheep sorting system using toy sheep, Raspberry Pi, and servo-controlled doors.

---

## 📋 Table of Contents

1. [Hardware Shopping List](#-hardware-shopping-list)
2. [Software Setup](#-software-setup)
3. [Wiring Guide](#-wiring-guide)
4. [Building the Physical Prototype](#-building-the-physical-prototype)
5. [Running the System](#-running-the-system)
6. [Calibration](#-calibration)
7. [Troubleshooting](#-troubleshooting)

---

## 🛒 Hardware Shopping List

### Budget: Under $80

| Item               | Specification                            | Price (USD) | Where to Buy         |
| ------------------ | ---------------------------------------- | ----------- | -------------------- |
| Raspberry Pi       | 3B+ or 4B (2GB)                          | $25-40      | Amazon, eBay         |
| USB Webcam         | 720p minimum                             | $8-15       | Amazon               |
| MicroSD Card       | 16GB+ Class 10                           | $5-8        | Amazon               |
| Power Supply       | 5V 3A (USB-C for Pi4, Micro USB for Pi3) | $8-10       | Amazon               |
| Servo Motors       | 2x SG90 (9g micro servo)                 | $3-5        | Amazon, AliExpress   |
| Jumper Wires       | Male-to-Female, 20+ pcs                  | $3-5        | Amazon               |
| Breadboard         | Mini breadboard                          | $2-3        | Amazon               |
| Toy Sheep          | 2 sizes (big & small)                    | $5-10       | Dollar store, Amazon |
| Building Materials | Cardboard, foam board                    | $3-5        | Dollar store         |

**Total: ~$60-80**

### Optional (Nice to Have)

| Item                | Purpose            | Price  |
| ------------------- | ------------------ | ------ |
| Pi Camera Module v2 | Better performance | $25-30 |
| Heat sinks          | Pi cooling         | $3-5   |
| Pi case             | Protection         | $5-10  |
| LED indicators      | Status display     | $2-3   |

---

## 💻 Software Setup

### Step 1: Prepare the SD Card

1. Download [Raspberry Pi Imager](https://www.raspberrypi.com/software/)
2. Flash **Raspberry Pi OS (64-bit)** to SD card
3. Enable SSH and WiFi during setup

### Step 2: Boot and Connect

```bash
# Connect via SSH or use monitor/keyboard
ssh pi@raspberrypi.local
# Default password: raspberry
```

### Step 3: Update System

```bash
sudo apt update && sudo apt upgrade -y
```

### Step 4: Install Dependencies

```bash
# Install system packages
sudo apt install -y python3-opencv python3-pip python3-venv git

# Create project folder
mkdir ~/sheep_sorter
cd ~/sheep_sorter

# Create virtual environment
python3 -m venv env
source env/bin/activate

# Install Python packages
pip install numpy
pip install RPi.GPIO
```

### Step 5: Copy Project Files

Copy these files from your PC to Raspberry Pi:

```
~/sheep_sorter/
├── toy_sheep_sorter.py    # Main program
├── sort.py                # SORT tracker
└── env/                   # Virtual environment
```

**Using SCP from your PC:**

```bash
scp E:\E-gen\src\toy_sheep_sorter.py pi@raspberrypi.local:~/sheep_sorter/
scp E:\E-gen\src\sort.py pi@raspberrypi.local:~/sheep_sorter/
```

---

## 🔌 Wiring Guide

### GPIO Pinout (Raspberry Pi)

```
                    Raspberry Pi GPIO
    ┌─────────────────────────────────────────┐
    │  (Pin 1)  3.3V  │●  ●│ 5V    (Pin 2)   │ ← Servo VCC (Red)
    │  (Pin 3)  GPIO2 │●  ●│ 5V    (Pin 4)   │
    │  (Pin 5)  GPIO3 │●  ●│ GND   (Pin 6)   │ ← Servo GND (Brown)
    │  (Pin 7)  GPIO4 │●  ●│ GPIO14(Pin 8)   │
    │  (Pin 9)  GND   │●  ●│ GPIO15(Pin 10)  │
    │  (Pin 11) GPIO17│●  ●│ GPIO18(Pin 12)  │ ← Servo 1 Signal (BIG)
    │  (Pin 13) GPIO27│●  ●│ GND   (Pin 14)  │ ← Servo 2 Signal (SMALL)
    │  ...            │    │ ...              │
    └─────────────────────────────────────────┘
```

### Servo Wiring

```
SG90 Servo (Big Door)           SG90 Servo (Small Door)
┌─────────────┐                 ┌─────────────┐
│   Brown ────┼──► GND (Pin 6)  │   Brown ────┼──► GND (Pin 6)
│   Red ──────┼──► 5V (Pin 2)   │   Red ──────┼──► 5V (Pin 2)
│   Orange ───┼──► GPIO17       │   Orange ───┼──► GPIO27
└─────────────┘    (Pin 11)     └─────────────┘    (Pin 13)
```

### Complete Wiring Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                      RASPBERRY PI                            │
│                                                              │
│   USB Port ◄────────────── USB Webcam                       │
│                                                              │
│   Pin 2 (5V) ─────────┬─────────────────┐                   │
│                       │                 │                    │
│   Pin 6 (GND) ───┬────┼────────────┐    │                   │
│                  │    │            │    │                    │
│   Pin 11 (GPIO17)│    │            │    │                   │
│        │         │    │            │    │                    │
│        │    ┌────┴────┴───┐  ┌────┴────┴───┐                │
│        └───►│  SERVO 1    │  │  SERVO 2    │                │
│             │  (BIG DOOR) │  │(SMALL DOOR) │◄── Pin 13      │
│             │ Brn Red Org │  │ Brn Red Org │    (GPIO27)    │
│             └─────────────┘  └─────────────┘                │
│                                                              │
│   USB-C/Micro ◄──────────── 5V 3A Power Supply              │
└──────────────────────────────────────────────────────────────┘
```

---

## 🏗️ Building the Physical Prototype

### Materials Needed

- Large cardboard box (for base)
- Foam board or cardboard (for walls)
- Hot glue gun
- Scissors/box cutter
- Popsicle sticks (for doors)
- Tape

### Step 1: Build the Base (Walkway)

```
Dimensions: ~40cm x 25cm

    ┌─────────────────────────────────────────┐
    │                WALKWAY                  │
    │   ◄─── 40cm ───►                       │
    │  ┌─────────────────────────────────┐   │ ▲
    │  │                                 │   │ │
    │  │    Sheep enter here ───►       │   │ 25cm
    │  │                                 │   │ │
    │  └─────────────────────────────────┘   │ ▼
    └─────────────────────────────────────────┘
```

### Step 2: Add Walls

- Cut foam board: 10-15cm high
- Glue along the edges of the base
- Leave entrance open at one end

### Step 3: Create Y-Junction

```
                    │ entrance │
                    │          │
                    └────┬─────┘
                         │
              ┌──────────┴──────────┐
              │                     │
         ┌────┴────┐          ┌────┴────┐
         │  Door 1 │          │  Door 2 │
         └────┬────┘          └────┬────┘
              │                     │
         ┌────▼────┐          ┌────▼────┐
         │   BIG   │          │  SMALL  │
         │   PEN   │          │   PEN   │
         └─────────┘          └─────────┘
```

### Step 4: Mount Servos

1. Hot glue servos at the junction point
2. Make sure servo horn can swing freely
3. Test movement before gluing permanently

### Step 5: Attach Door Flaps

1. Cut small cardboard/foam pieces (door size)
2. Attach to servo horn with hot glue
3. Door should block path when closed (0°)
4. Door should open path when open (90°)

### Step 6: Mount Camera

- Position camera 15-20cm above walkway
- Angle down to see the entire walkway
- Secure with tape or mount

### Step 7: Mount Raspberry Pi

- Attach Pi to side of structure
- Keep USB ports accessible
- Ensure good ventilation

---

## ▶️ Running the System

### Step 1: Connect Everything

1. Connect USB webcam to Pi
2. Connect servo wires to GPIO pins
3. Power on the Pi

### Step 2: Start the Program

```bash
cd ~/sheep_sorter
source env/bin/activate
python toy_sheep_sorter.py
```

### Step 3: Test Doors

- Press **'b'** to test big door
- Press **'s'** to test small door
- Doors should open and close after 3 seconds

### Step 4: Test with Toy Sheep

1. Place a toy sheep at the entrance
2. Slide it through the walkway
3. Watch it get detected and sorted!

---

## 🎨 Calibration

### Color Calibration (Important!)

The system detects sheep by **color**. You need to calibrate it for your specific toy sheep.

1. Press **'c'** to enter calibration mode
2. You'll see sliders for HSV values
3. Adjust until ONLY your toy sheep appears white in the mask
4. Press **'q'** to save

```
For WHITE toys:    H: 0-180, S: 0-50, V: 150-255
For BROWN toys:    H: 10-20, S: 100-255, V: 100-255
For BLACK toys:    H: 0-180, S: 0-255, V: 0-50
For COLORED toys:  Adjust based on toy color
```

### Size Threshold Calibration

1. Run the system with `toy_sheep_sorter.py`
2. Move a BIG toy sheep through - note the `Area:` value
3. Move a SMALL toy sheep through - note the `Area:` value
4. Edit `toy_sheep_sorter.py`:

```python
BIG_SHEEP_AREA_THRESHOLD = 8000  # Set between big and small areas
```

**Example:**

- Big toy area: 12000
- Small toy area: 5000
- Set threshold: 8000 (in the middle)

### Line Position Calibration

Adjust where the counting line is:

```python
LINE_Y = 300  # Y position of the counting line (0 = top, 480 = bottom)
```

---

## 🔧 Troubleshooting

### Problem: Camera not detected

```bash
# Check if camera is connected
ls /dev/video*
# Should show: /dev/video0

# Test camera
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'FAIL')"
```

**Fix:** Try different USB port, check cable, reboot Pi

### Problem: Servos not moving

```bash
# Test GPIO
python3 -c "import RPi.GPIO as GPIO; print('GPIO OK')"
```

**Fixes:**

- Check wiring connections
- Ensure 5V and GND are connected
- Try different GPIO pins

### Problem: Toy sheep not detected

1. Press **'c'** for calibration mode
2. Make sure background is different color from toy
3. Adjust HSV values until toy is detected
4. Use solid color background (plain paper)

### Problem: Both sizes classified the same

- Measure actual pixel areas printed on screen
- Adjust `BIG_SHEEP_AREA_THRESHOLD`
- Make sure camera distance is consistent

### Problem: Multiple detections for one sheep

```python
# Increase minimum contour area
MIN_CONTOUR_AREA = 2000  # Increase this value
```

### Problem: System is slow

```python
# Reduce frame size
FRAME_WIDTH = 320   # Smaller = faster
FRAME_HEIGHT = 240
```

---

## 📁 Project Files Summary

```
~/sheep_sorter/
├── toy_sheep_sorter.py   # Main program (color-based, no YOLO)
├── sort.py               # SORT tracker algorithm
└── env/                  # Python virtual environment
```

---

## ✅ Checklist Before Running

- [ ] Raspberry Pi powered on
- [ ] USB webcam connected
- [ ] Servo 1 (Big) connected to GPIO17
- [ ] Servo 2 (Small) connected to GPIO27
- [ ] Servos connected to 5V and GND
- [ ] Camera positioned above walkway
- [ ] Virtual environment activated
- [ ] Color calibration done

---

## 🎯 Quick Commands Reference

| Command                      | Action                 |
| ---------------------------- | ---------------------- |
| `python toy_sheep_sorter.py` | Start the system       |
| Press `q`                    | Quit                   |
| Press `c`                    | Color calibration mode |
| Press `b`                    | Test big door          |
| Press `s`                    | Test small door        |

---

## 📞 Next Steps

After successful prototype:

1. **Upgrade to YOLO** - For real sheep detection
2. **Add MQTT** - For remote monitoring
3. **Add database** - Log all sheep counts
4. **Add web dashboard** - View stats remotely
5. **Upgrade hardware** - Pi 4, Pi Camera, metal frame

---

Good luck with your prototype! 🐑🚀

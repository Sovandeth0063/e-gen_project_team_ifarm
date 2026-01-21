# Super Simple Sheep Sorter Guide

## What You’ll Do

Sort sheep by color using a Raspberry Pi. No coding or electronics skills needed. Just follow these steps!

---

## What You Need

- Raspberry Pi 4
- Flash drive
- 2x MG90s servo motors
- Jumper wires
- Breadboard
- Sheep pen

---

## How It Works

1. Pi runs a program.
2. Camera sees sheep.
3. If sheep is red, big gate opens. If blue, small gate opens.
4. Sheep walks in.

---

## What Each Part Does

- Pi: Runs the program.
- Flash drive: Installs Pi OS.
- Servos: Open/close gates.
- Wires & breadboard: Connect everything.
- Sheep pen: Where sheep go.

---

## Build Steps (Detailed)

### 1. Prepare the Raspberry Pi

1. Plug your flash drive into your computer.
2. Download and open "Raspberry Pi Imager" from raspberrypi.com.
3. In the Imager, choose "Raspberry Pi OS (32-bit)".
4. Select your flash drive as the storage.
5. Click "Write" and wait for it to finish.
6. Remove the flash drive when done.

### 2. Set Up the Pi

1. Put the flash drive into the Raspberry Pi.
2. Connect a monitor, keyboard, and mouse to the Pi.
3. Plug in the power. The Pi will turn on.
4. Follow the on-screen steps: pick your language, connect to WiFi, set a password.

### 3. Place Hardware

1. Put the Pi and breadboard close to the sheep pen gates.
2. Make sure you can reach the gates with the servo wires.

### 4. Connect the Servos

For each servo motor:

- Red wire → 5V pin on Pi (power)
- Brown or black wire → GND pin on Pi (ground)
- Orange or yellow wire:
  - Servo 1 (big gate): connect to GPIO17 (pin 11)
  - Servo 2 (small gate): connect to GPIO27 (pin 13)

Use the breadboard to help connect wires if needed. Double-check the colors and pins!

**Tip:** Search "Raspberry Pi 4 pinout" for a picture of the pins.

### 5. Install the Program

1. On the Pi, click the menu and open "Terminal" (black icon).
2. Type:
   - `sudo apt update && sudo apt install python3-pip`
   - Press Enter and wait for it to finish.
3. Type:
   - `pip3 install opencv-python RPi.GPIO numpy`
   - Press Enter and wait for it to finish.
4. Copy the file `toy_sheep_sorter.py` onto the Pi (use a USB drive, email, or download).
5. Put the file in your "Documents" or "Downloads" folder.

### 6. Run the Program

1. In Terminal, type:
   - `cd Documents` (or `cd Downloads` if you put the file there)
2. Type:
   - `python3 toy_sheep_sorter.py`
3. A camera window should open. If not, check the error message.

### 7. Test the System

1. Place a sheep in front of the camera.
2. If the sheep is red, the big gate should open.
3. If the sheep is blue, the small gate should open.
4. The gate will close after a few seconds.
5. Try both colors to make sure both gates work.

---

## Wiring (Quick View)

```
Pi 5V  --- Red (servo)
Pi GND --- Brown/Black (servo)
Pi GPIO17 --- Orange/Yellow (servo 1)
Pi GPIO27 --- Orange/Yellow (servo 2)
```

Search "Raspberry Pi 4 pinout" for a picture if needed.

---

## What Happens

- Camera shows sheep.
- Red sheep = big gate opens.
- Blue sheep = small gate opens.
- Gates close after a few seconds.

---

## How Sorting Works

1. Camera sees sheep.
2. If red, open big gate. If blue, open small gate.
3. Close gate after a few seconds.

---

## Pen Setup

1. Camera above walkway.
2. Pi and breadboard near gates.
3. Attach servos to gates.
4. Gates must move freely.

---

## If It Doesn’t Work

- Check wires: Red = 5V, Brown/Black = GND, Orange/Yellow = GPIO.
- Servos not blocked.
- Program running? Ask for help if stuck.

---

## Quick Checklist

- [ ] Pi on
- [ ] Wires correct
- [ ] Servos move
- [ ] Camera works
- [ ] Red = big, blue = small

---

## Want More?

- Add AI for smarter sorting
- Control gates from your phone
- Track sheep with data

---

## Files Needed

- `toy_sheep_sorter.py`

---

## Problems?

- Camera not working? Try another USB port or restart Pi.
- Servos not moving? Check wires and program.
- Gate stuck? Remove anything blocking servo.

---

## Done!

You don’t need to know coding or electronics. Just follow the steps. Ask for help if you get stuck. Good luck!

from datetime import datetime
# ======================== DATABASE SETUP ========================

import sqlite3
import os
from datetime import datetime
# ======================== DATABASE SETUP ========================

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'sheep_sorting_data.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS sheep_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            track_id INTEGER,
            class_id TEXT,
            class_name TEXT,
            bbox_x INTEGER,
            bbox_y INTEGER,
            bbox_w INTEGER,
            bbox_h INTEGER,
            confidence REAL,
            center_x INTEGER,
            center_y INTEGER,
            door_action TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_sheep_event(track_id, class_id, class_name, bbox, confidence, center, door_action):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO sheep_events (
            timestamp, track_id, class_id, class_name, bbox_x, bbox_y, bbox_w, bbox_h, confidence, center_x, center_y, door_action
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        datetime.now().isoformat(timespec='seconds'),
        track_id,
        class_id,
        class_name,
        bbox[0], bbox[1], bbox[2], bbox[3],
        confidence,
        center[0], center[1],
        door_action
    ))
    conn.commit()
    conn.close()
"""
Sheep Sorting System - Complete with Door Control
For Raspberry Pi 3B+/4B with 2 servo-controlled doors
Budget: Under $80
"""

import numpy as np
import cv2
import math
import time
from sort import Sort

# ======================== GPIO SETUP (Raspberry Pi) ========================

# Try to import RPi.GPIO, mock it if running on PC for testing
try:
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    PI_MODE = True
    print("Running on Raspberry Pi - GPIO enabled")
except ImportError:
    PI_MODE = False
    print("Running on PC - GPIO disabled (simulation mode)")


# ======================== CONFIGURATION ========================

# ----- Hardware Pins -----
SERVO_BIG_DOOR_PIN = 17     # GPIO 17 (Pin 11) - Big sheep door
SERVO_SMALL_DOOR_PIN = 27   # GPIO 27 (Pin 13) - Small sheep door

# ----- Servo Settings -----
SERVO_FREQ = 50             # 50Hz for SG90 servo
DOOR_OPEN_ANGLE = 60        # Angle when door is open
DOOR_CLOSED_ANGLE = 0       # Angle when door is closed
DOOR_OPEN_TIME = 3.0        # Seconds to keep door open

# ----- Camera Settings -----
VIDEO_PATH = 0              # 1 = USB webcam
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
PROCESS_EVERY_N_FRAMES = 2


# ----- Model Settings -----
import os
YOLO_MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "Toy_Sheep_training", "training", "models", "yolov8_toy_sheep", "weights", "best.pt")
CONFIDENCE_THRESHOLD = 0.3

# ----- Detection Line -----
LINE_COORDS = [100, 200, 540, 350]
# [x1, y1, x2, y2]



# ----- Tracker Settings -----
TRACKER_MAX_AGE = 20
TRACKER_MIN_HITS = 3
TRACKER_IOU_THRESHOLD = 0.3


# ======================== DOOR CONTROLLER ========================

class DoorController:
    """Controls two servo doors for sheep sorting"""
    
    def __init__(self):
        self.big_door_open = False
        self.small_door_open = False
        self.big_door_timer = 0
        self.small_door_timer = 0
        
        if PI_MODE:
            # Setup GPIO for servos
            GPIO.setup(SERVO_BIG_DOOR_PIN, GPIO.OUT)
            GPIO.setup(SERVO_SMALL_DOOR_PIN, GPIO.OUT)
            
            # Create PWM instances
            self.servo_big = GPIO.PWM(SERVO_BIG_DOOR_PIN, SERVO_FREQ)
            self.servo_small = GPIO.PWM(SERVO_SMALL_DOOR_PIN, SERVO_FREQ)
            
            # Start with doors closed
            self.servo_big.start(self._angle_to_duty(DOOR_CLOSED_ANGLE))
            self.servo_small.start(self._angle_to_duty(DOOR_CLOSED_ANGLE))
            
            time.sleep(0.5)  # Wait for servos to move
            print("Door controller initialized")
    
    def _angle_to_duty(self, angle):
        """Convert angle (0-180) to duty cycle (2-12)"""
        return 2 + (angle / 18)
    
    def open_big_door(self):
        """Open the big sheep door and close the small door"""
        if not self.big_door_open:
            print("🚪 Opening BIG sheep door...")
            if PI_MODE:
                self.servo_big.ChangeDutyCycle(self._angle_to_duty(DOOR_OPEN_ANGLE))
            self.big_door_open = True
            self.big_door_timer = time.time()
        # Always close the small door when opening the big door
        if self.small_door_open:
            print("🚪 Closing SMALL sheep door (big sheep detected)...")
            if PI_MODE:
                self.servo_small.ChangeDutyCycle(self._angle_to_duty(DOOR_CLOSED_ANGLE))
            self.small_door_open = False
    
    def open_small_door(self):
        """Open the small sheep door only (do not open big door)"""
        if not self.small_door_open:
            print("🚪 Opening SMALL sheep door...")
            if PI_MODE:
                self.servo_small.ChangeDutyCycle(self._angle_to_duty(DOOR_OPEN_ANGLE))
            self.small_door_open = True
            self.small_door_timer = time.time()
    
    def update(self):
        """Check and auto-close doors after timeout"""
        current_time = time.time()
        
        # Auto-close big door
        if self.big_door_open and (current_time - self.big_door_timer) > DOOR_OPEN_TIME:
            print("🚪 Closing BIG sheep door...")
            if PI_MODE:
                self.servo_big.ChangeDutyCycle(self._angle_to_duty(DOOR_CLOSED_ANGLE))
            self.big_door_open = False
        
        # Auto-close small door
        if self.small_door_open and (current_time - self.small_door_timer) > DOOR_OPEN_TIME:
            print("🚪 Closing SMALL sheep door...")
            if PI_MODE:
                self.servo_small.ChangeDutyCycle(self._angle_to_duty(DOOR_CLOSED_ANGLE))
            self.small_door_open = False
    
    def cleanup(self):
        """Cleanup GPIO on exit"""
        if PI_MODE:
            self.servo_big.stop()
            self.servo_small.stop()
            GPIO.cleanup()
            print("GPIO cleaned up")


# ======================== HELPER FUNCTIONS ========================

def line_equation(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    A = y2 - y1
    B = x1 - x2
    C = -A * x1 - B * y1
    return A, B, C


def point_on_one_side(point, A, B, C):
    x, y = point
    return A * x + B * y + C


# ======================== MAIN SYSTEM ========================

def main():
    print("\n" + "="*60)
    print("    🐑 SHEEP SORTING SYSTEM - PROTOTYPE")
    print("="*60)
    print(f"  Mode: {'Raspberry Pi' if PI_MODE else 'PC Simulation'}")
    print(f"  Big door GPIO: {SERVO_BIG_DOOR_PIN}")
    print(f"  Small door GPIO: {SERVO_SMALL_DOOR_PIN}")
    print("="*60 + "\n")
    
    # Initialize database
    init_db()
    # Initialize door controller
    door_controller = DoorController()
    
    # Load YOLO model
    from ultralytics import YOLO
    print("Loading YOLO model...")
    model = YOLO(YOLO_MODEL_PATH)
    
    CLASS_NAMES = ["person", "bicycle", "car", "motorcycle", "airplane", "bus", 
                   "train", "truck", "boat", "traffic light", "fire hydrant", 
                   "stop sign", "parking meter", "bench", "bird", "cat", "dog", 
                   "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe",
                   "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
                   "skis", "snowboard", "sports ball", "kite", "baseball bat",
                   "baseball glove", "skateboard", "surfboard", "tennis racket",
                   "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl",
                   "banana", "apple", "sandwich", "orange", "broccoli", "carrot",
                   "hot dog", "pizza", "donut", "cake", "chair", "sofa", 
                   "potted plant", "bed", "dining table", "toilet", "tvmonitor",
                   "laptop", "mouse", "remote", "keyboard", "cell phone", 
                   "microwave", "oven", "toaster", "sink", "refrigerator", "book",
                   "clock", "vase", "scissors", "teddy bear", "hair drier", 
                   "toothbrush"]
    
    # Setup camera
    print("Initializing camera...")
    cap = cv2.VideoCapture(VIDEO_PATH)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    image_total_area = FRAME_WIDTH * FRAME_HEIGHT
    
    # Initialize tracker
    tracker = Sort(max_age=TRACKER_MAX_AGE, min_hits=TRACKER_MIN_HITS, 
                   iou_threshold=TRACKER_IOU_THRESHOLD)
    
    # Line setup
    limits = LINE_COORDS
    A, B, C = line_equation((limits[0], limits[1]), (limits[2], limits[3]))
    
    # Counting state
    total_big_sheep = []
    total_small_sheep = []
    sheep_data = {}
    
    # Performance
    frame_count = 0
    fps_time = time.time()
    fps = 0
    
    print("\nControls: 'q' = quit, 'b' = test big door, 's' = test small door")
    print("Starting...\n")
    
    try:
        while True:
            success, img = cap.read()
            if not success:
                break
            
            frame_count += 1
            if frame_count % PROCESS_EVERY_N_FRAMES != 0:
                continue
            
            img = cv2.resize(img, (FRAME_WIDTH, FRAME_HEIGHT))
            
            # Detection
            results = model(img, imgsz=320, conf=CONFIDENCE_THRESHOLD, verbose=False)
            detections = np.empty((0, 5))
            
            for r in results:
                for box in r.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    
                    if CLASS_NAMES[cls] == "sheep":
                        detections = np.vstack((detections, [x1, y1, x2, y2, conf]))
            
            # Tracking
            results_tracker = tracker.update(detections) if len(detections) > 0 else tracker.update(np.empty((0, 5)))
            
            # Draw line
            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 0, 255), 3)
            
            # Process tracked sheep
            for result in results_tracker:
                x1, y1, x2, y2, track_id = map(int, result)
                w, h = x2 - x1, y2 - y1
                cx, cy = x1 + w // 2, y1 + h // 2

                # Find the matching detection for this track_id
                matched_class_id = None
                matched_class_name = None
                matched_conf = None
                for r in results:
                    for box in r.boxes:
                        bx1, by1, bx2, by2 = map(int, box.xyxy[0])
                        if abs(bx1-x1)<5 and abs(by1-y1)<5 and abs(bx2-x2)<5 and abs(by2-y2)<5:
                            matched_class_id = int(box.cls[0])
                            matched_class_name = model.names[matched_class_id] if hasattr(model, 'names') else str(matched_class_id)
                            matched_conf = float(box.conf[0])
                            break
                    if matched_class_name is not None:
                        break

                # Draw
                cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 255), 2)
                cv2.circle(img, (cx, cy), 4, (255, 0, 255), -1)

                # Check line crossing
                current_side = point_on_one_side((cx, cy), A, B, C)

                if track_id not in sheep_data:
                    sheep_data[track_id] = {'previous_side': current_side, 'counted': False}
                else:
                    prev_side = sheep_data[track_id]['previous_side']
                    if prev_side * current_side < 0 and not sheep_data[track_id]['counted']:
                        bbox = (x1, y1, w, h)
                        center = (cx, cy)
                        class_id = matched_class_name.upper() if matched_class_name else 'UNKNOWN'
                        class_name = class_id
                        conf = matched_conf if matched_conf is not None else 0.0
                        if class_id == 'BIG':
                            total_big_sheep.append(track_id)
                            door_controller.open_big_door()  # 🚪 Open big door, close small door
                            print(f"🐑 BIG sheep #{track_id} → Opening BIG door, closing SMALL door")
                            log_sheep_event(track_id, class_id, class_name, bbox, conf, center, 'BIG_DOOR_OPEN')
                            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 3)
                        elif class_id == 'SMALL':
                            total_small_sheep.append(track_id)
                            door_controller.open_small_door()  # 🚪 Open only small door
                            print(f"🐑 SMALL sheep #{track_id} → Opening SMALL door only")
                            log_sheep_event(track_id, class_id, class_name, bbox, conf, center, 'SMALL_DOOR_OPEN')
                            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 3)
                        else:
                            print(f"🐑 Unknown sheep class for track {track_id}")
                        sheep_data[track_id]['counted'] = True
                    sheep_data[track_id]['previous_side'] = current_side

                # Label
                label = class_id if class_id else f"ID:{track_id}"
                cv2.putText(img, label, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
            # Update doors (auto-close after timeout)
            door_controller.update()
            
            # Calculate FPS
            if time.time() - fps_time > 1.0:
                fps = frame_count / (time.time() - fps_time)
                frame_count = 0
                fps_time = time.time()
            
            # Draw improved UI overlay

            # --- Info Panel ---
            panel_height = 70
            overlay = img.copy()
            cv2.rectangle(overlay, (0, 0), (FRAME_WIDTH, panel_height), (40, 40, 40), -1)
            alpha = 0.8
            img = cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0)


            # --- Data Labels ---
            big_door_status = "OPEN" if door_controller.big_door_open else "CLOSED"
            small_door_status = "OPEN" if door_controller.small_door_open else "CLOSED"

            # Improved vertical spacing to prevent overlap
            y_start = 22
            y_gap = 22
            x_left = 18
            x_right = 170

            # Big sheep count and door
            cv2.putText(img, f"BIG SHEEP: {len(total_big_sheep)}", (x_left, y_start), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 255, 0), 1)
            cv2.putText(img, f"DOOR: {big_door_status}", (x_right, y_start), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 255, 0) if big_door_status=="OPEN" else (0, 100, 0), 1)

            # Small sheep count and door
            cv2.putText(img, f"SMALL SHEEP: {len(total_small_sheep)}", (x_left, y_start + y_gap), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 165, 255), 1)
            cv2.putText(img, f"DOOR: {small_door_status}", (x_right, y_start + y_gap), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 165, 255) if small_door_status=="OPEN" else (100, 80, 0), 1)

            # FPS (top right)
            cv2.putText(img, f"FPS: {fps:.1f}", (FRAME_WIDTH - 110, y_start), cv2.FONT_HERSHEY_DUPLEX, 0.65, (255, 255, 0), 1)

            # Instructions (bottom panel)
            bottom_panel_height = 28
            cv2.rectangle(img, (0, FRAME_HEIGHT-bottom_panel_height), (FRAME_WIDTH, FRAME_HEIGHT), (40, 40, 40), -1)
            cv2.putText(img, "Press 'q' to quit | 'b' = big door | 's' = small door", (16, FRAME_HEIGHT-8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (180, 180, 180), 1)

            # Show
            cv2.imshow("Sheep Sorter", img)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('b'):
                door_controller.open_big_door()
            elif key == ord('s'):
                door_controller.open_small_door()
    
    except KeyboardInterrupt:
        print("\nStopped by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        door_controller.cleanup()
        
        print("\n" + "="*60)
        print("FINAL RESULTS")
        print("="*60)
        print(f"Big Sheep:   {len(total_big_sheep)}")
        print(f"Small Sheep: {len(total_small_sheep)}")
        print(f"Total:       {len(total_big_sheep) + len(total_small_sheep)}")
        print("="*60)


if __name__ == "__main__":
    main()

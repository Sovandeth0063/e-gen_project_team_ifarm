# ...existing code from sheep_sorter_complete.py...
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

# ======================== CONSTANTS & IMPORTS ========================
import time
import cv2
import sys
# Try to import Ultralytics YOLO and onnxruntime
try:
    from ultralytics import YOLO as YOLO_ULTRA
    ULTRA_AVAILABLE = True
except ImportError:
    ULTRA_AVAILABLE = False
try:
    # pyrefly: ignore [missing-import]
    import onnxruntime as ort
    ORT_AVAILABLE = True
except ImportError:
    ORT_AVAILABLE = False
import numpy as np
from sort import Sort
import os
import sqlite3
from datetime import datetime

# GPIO/Servo pin and timing settings
SERVO_BIG_DOOR_PIN = 17  # BCM pin for big door servo
SERVO_SMALL_DOOR_PIN = 27  # BCM pin for small door servo
SERVO_FREQ = 50  # Hz
DOOR_OPEN_ANGLE = 90
DOOR_CLOSED_ANGLE = 0
DOOR_OPEN_TIME = 3.0  # seconds


# YOLO and camera settings
BASE_DIR = os.path.dirname(__file__)
PT_MODEL_PATH = os.path.join(BASE_DIR, "..", "ifarm", "best.pt")
ONNX_MODEL_PATH = os.path.join(BASE_DIR, "..", "ifarm", "best.onnx")
VIDEO_PATH = 0  # 0 for webcam, or path to video file
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
PROCESS_EVERY_N_FRAMES = 1
INPUT_SIZE = 512  # Model input size (YOLOv8 default)
HEADLESS_MODE = False  # Set to True to disable visual window GUI
CONFIDENCE_THRESHOLD = 0.35  # Confidence threshold for sheep detections

# Line for sheep crossing (x1, y1, x2, y2)
LINE_COORDS = (100, 300, 540, 300)
# ----- Tracker Settings -----
TRACKER_MAX_AGE = 20
TRACKER_MIN_HITS = 3
TRACKER_IOU_THRESHOLD = 0.3


# ======================== DOOR CONTROLLER ========================

# ======================== DOOR CONTROLLER (CLEANED) ========================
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

    def emergency_open_big(self):
        """Emergency: Open big door and keep it open until manually closed."""
        print("🚨 EMERGENCY: Forcing BIG sheep door OPEN!")
        if PI_MODE:
            self.servo_big.ChangeDutyCycle(self._angle_to_duty(DOOR_OPEN_ANGLE))
        self.big_door_open = True
        self.big_door_timer = float('inf')  # Prevent auto-close

    def emergency_open_small(self):
        """Emergency: Open small door and keep it open until manually closed."""
        print("🚨 EMERGENCY: Forcing SMALL sheep door OPEN!")
        if PI_MODE:
            self.servo_small.ChangeDutyCycle(self._angle_to_duty(DOOR_OPEN_ANGLE))
        self.small_door_open = True
        self.small_door_timer = float('inf')  # Prevent auto-close

    def emergency_close_all(self):
        """Emergency: Close both doors immediately."""
        print("🚨 EMERGENCY: Forcing ALL doors CLOSED!")
        if PI_MODE:
            self.servo_big.ChangeDutyCycle(self._angle_to_duty(DOOR_CLOSED_ANGLE))
            self.servo_small.ChangeDutyCycle(self._angle_to_duty(DOOR_CLOSED_ANGLE))
        self.big_door_open = False
        self.small_door_open = False
        self.big_door_timer = 0
        self.small_door_timer = 0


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


DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'sheep_sorting_data.db')

def init_db():
    """Initialize database and create tables if they do not exist."""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS sheep_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                track_id INTEGER NOT NULL,
                class_id TEXT NOT NULL,
                class_name TEXT NOT NULL,
                bbox_x INTEGER NOT NULL,
                bbox_y INTEGER NOT NULL,
                bbox_w INTEGER NOT NULL,
                bbox_h INTEGER NOT NULL,
                confidence REAL NOT NULL,
                center_x INTEGER NOT NULL,
                center_y INTEGER NOT NULL,
                door_action TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error initializing database: {e}")

def log_sheep_event(track_id, class_id, class_name, bbox, confidence, center, door_action):
    """Log a sheep detection event to the SQLite database."""
    try:
        init_db()  # Ensure database and table are created
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        timestamp = datetime.now().isoformat()
        x, y, w, h = bbox
        cx, cy = center
        c.execute('''
            INSERT INTO sheep_events (
                timestamp, track_id, class_id, class_name, 
                bbox_x, bbox_y, bbox_w, bbox_h, 
                confidence, center_x, center_y, door_action
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (timestamp, track_id, class_id, class_name, x, y, w, h, confidence, cx, cy, door_action))
        conn.commit()
        conn.close()
        print(f"Logged event to database: Track {track_id} ({class_id}) -> {door_action}")
    except Exception as e:
        print(f"Error logging to database: {e}")


# ======================== MAIN SYSTEM ========================

def main():
    print("\n" + "="*60)
    print("    🐑 SHEEP SORTING SYSTEM - PROTOTYPE")
    print("="*60)
    print(f"  Mode: {'Raspberry Pi' if PI_MODE else 'PC Simulation'}")
    print(f"  Big door GPIO: {SERVO_BIG_DOOR_PIN}")
    print(f"  Small door GPIO: {SERVO_SMALL_DOOR_PIN}")
    print("="*60 + "\n")
    
    # Initialize door controller
    door_controller = DoorController()
    # Model selection logic
    model_type = None
    model = None
    CLASS_NAMES = ["big", "small"]  # Default, update if needed
    if ULTRA_AVAILABLE and os.path.exists(PT_MODEL_PATH):
        print(f"Loading YOLOv8 .pt model: {PT_MODEL_PATH}")
        model = YOLO_ULTRA(PT_MODEL_PATH)
        model_type = "ultralytics"
        print("YOLOv8 .pt model loaded (Ultralytics)")
        if hasattr(model, 'names'):
            CLASS_NAMES = model.names
        print(f"Model classes: {CLASS_NAMES}")
    elif ORT_AVAILABLE and os.path.exists(ONNX_MODEL_PATH):
        print(f"Loading YOLOv8 ONNX model: {ONNX_MODEL_PATH}")
        ort_session = ort.InferenceSession(ONNX_MODEL_PATH)
        model_type = "onnxruntime"
        print("YOLOv8 ONNX model loaded (onnxruntime)")
        # CLASS_NAMES stays as default unless you want to load from file
        print(f"Model classes: {CLASS_NAMES}")
    else:
        print("ERROR: No compatible YOLO model or runtime found.\nInstall ultralytics or onnxruntime and ensure model files exist.")
        sys.exit(1)
    
    # Setup camera
    print("Initializing camera...")
    cap = cv2.VideoCapture(VIDEO_PATH)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    # Camera check
    if not cap.isOpened():
        print("ERROR: Could not open webcam/camera device. Please check your camera connection and VIDEO_PATH setting.")
        sys.exit(2)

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
    sheep_size_history = {}  # track_id: area
    
    # Performance
    frame_count = 0
    fps_time = time.time()
    fps = 0
    
    print("\nControls: 'q' = quit, 'b' = open big door, 's' = open small door")
    print("          'E' = EMERGENCY open BIG, 'e' = EMERGENCY open SMALL, 'c' = EMERGENCY close ALL")
    print("Starting...\n")
    
    try:
        while True:
            success, img = cap.read()
            if not success:
                break
            
            frame_count += 1
            if frame_count % PROCESS_EVERY_N_FRAMES != 0:
                continue
            
            # Resize for display and for model input
            img_disp = cv2.resize(img, (FRAME_WIDTH, FRAME_HEIGHT))
            img_resized = cv2.resize(img, (INPUT_SIZE, INPUT_SIZE))

            detections = np.empty((0, 5))
            detected_any = False
            sheep_boxes = []  # (x1, y1, x2, y2, conf, area, class_id)

            if model_type == "ultralytics":
                # Use Ultralytics YOLO .pt
                results = model(img_resized, imgsz=INPUT_SIZE, verbose=False)
                for r in results:
                    boxes = r.boxes
                    for box in boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        # Map to display size
                        x1 = int(x1 * FRAME_WIDTH / INPUT_SIZE)
                        y1 = int(y1 * FRAME_HEIGHT / INPUT_SIZE)
                        x2 = int(x2 * FRAME_WIDTH / INPUT_SIZE)
                        y2 = int(x2 * FRAME_HEIGHT / INPUT_SIZE)
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        label = CLASS_NAMES[cls] if cls < len(CLASS_NAMES) else str(cls)
                        color = (0, 255, 0)
                        area = (x2 - x1) * (y2 - y1)
                        cv2.rectangle(img_disp, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(img_disp, f"{label} {conf:.1%}", (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                        print(f"Detected: {label} ({conf:.2f}) at [{x1},{y1},{x2},{y2}] area={area}")
                        if label.lower() == 'big':
                            logic_class_id = 'BIG'
                        elif label.lower() == 'small':
                            logic_class_id = 'SMALL'
                        else:
                            logic_class_id = 'UNKNOWN'
                        detections = np.vstack((detections, [x1, y1, x2, y2, conf]))
                        sheep_boxes.append((x1, y1, x2, y2, conf, area, logic_class_id))
                        detected_any = True
                if not detected_any:
                    print("No objects detected in this frame.")
            elif model_type == "onnxruntime":
                # Use ONNX Runtime
                # Save the resized input image for debugging
                cv2.imwrite("debug_onnx_input.jpg", img_resized)
                img_in = img_resized.astype(np.float32) / 255.0
                img_in = np.transpose(img_in, (2, 0, 1))[np.newaxis, ...]
                ort_inputs = {ort_session.get_inputs()[0].name: img_in}
                outputs = ort_session.run(None, ort_inputs)
                
                # YOLOv8 ONNX output shape is [1, 6, 5376] (cx, cy, w, h, class_0, class_1)
                predictions = np.squeeze(outputs[0]).T  # Shape [5376, 6]
                
                boxes_list = []
                confidences_list = []
                class_ids_list = []
                detected_class_names = set()
                
                for pred in predictions:
                    class_scores = pred[4:]
                    class_id = int(np.argmax(class_scores))
                    conf = float(class_scores[class_id])
                    
                    if conf > CONFIDENCE_THRESHOLD:
                        cx, cy, w, h = pred[0:4]
                        x1 = cx - w / 2
                        y1 = cy - h / 2
                        boxes_list.append([float(x1), float(y1), float(w), float(h)])
                        confidences_list.append(conf)
                        class_ids_list.append(class_id)
                
                # Apply Non-Maximum Suppression (NMS) to clear overlapping boxes
                indices = cv2.dnn.NMSBoxes(boxes_list, confidences_list, CONFIDENCE_THRESHOLD, 0.45)
                
                if len(indices) > 0:
                    indices = np.array(indices).flatten()
                    for idx in indices:
                        box = boxes_list[idx]
                        conf = confidences_list[idx]
                        class_id = class_ids_list[idx]
                        
                        x1 = int(box[0] * FRAME_WIDTH / INPUT_SIZE)
                        y1 = int(box[1] * FRAME_HEIGHT / INPUT_SIZE)
                        w_scaled = int(box[2] * FRAME_WIDTH / INPUT_SIZE)
                        h_scaled = int(box[3] * FRAME_HEIGHT / INPUT_SIZE)
                        x2 = x1 + w_scaled
                        y2 = y1 + h_scaled
                        area = w_scaled * h_scaled
                        
                        label = CLASS_NAMES[class_id] if class_id < len(CLASS_NAMES) else str(class_id)
                        detected_class_names.add(label)
                        
                        color = (0, 255, 0)
                        cv2.rectangle(img_disp, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(img_disp, f"{label} {conf:.1%}", (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                        print(f"Detected: {label} ({conf:.2f}) at [{x1},{y1},{x2},{y2}] area={area}")
                        
                        if label.lower() == 'big':
                            logic_class_id = 'BIG'
                        elif label.lower() == 'small':
                            logic_class_id = 'SMALL'
                        else:
                            logic_class_id = 'UNKNOWN'
                            
                        detections = np.vstack((detections, [x1, y1, x2, y2, conf]))
                        sheep_boxes.append((x1, y1, x2, y2, conf, area, logic_class_id))
                        detected_any = True
                        
                if detected_class_names:
                    print(f"ONNX detected class names in this frame: {detected_class_names}")
                if not detected_any:
                    print("No objects detected in this frame.")
            else:
                print("No valid model loaded.")
                break

            # Determine size threshold for big/small sheep (use median area if >1 sheep, else fixed threshold)
            # (No longer needed for class assignment, but can keep for reference)
            size_threshold = None
            if sheep_boxes:
                areas = [b[5] for b in sheep_boxes]
                if len(areas) > 1:
                    size_threshold = np.median(areas)
                else:
                    size_threshold = 0.5 * FRAME_WIDTH * FRAME_HEIGHT / 10  # fallback threshold
            if not detected_any:
                print("No objects detected in this frame.")
            
            # Tracking

            results_tracker = tracker.update(detections) if len(detections) > 0 else tracker.update(np.empty((0, 5)))

            # Draw line
            cv2.line(img_disp, (limits[0], limits[1]), (limits[2], limits[3]), (0, 0, 255), 3)

            # Process tracked sheep (tracking logic remains, but don't redraw boxes/labels)
            for idx, result in enumerate(results_tracker):
                x1, y1, x2, y2, track_id = map(int, result)
                w, h = x2 - x1, y2 - y1
                cx, cy = x1 + w // 2, y1 + h // 2
                # Find the matching detection for this tracker (by IoU or nearest center)
                matched_class_id = 'UNKNOWN'
                min_dist = float('inf')
                for det in sheep_boxes:
                    dx1, dy1, dx2, dy2, dconf, darea, dclass_id = det
                    dcx, dcy = dx1 + (dx2 - dx1) // 2, dy1 + (dy2 - dy1) // 2
                    dist = abs(cx - dcx) + abs(cy - dcy)
                    if dist < min_dist:
                        min_dist = dist
                        matched_class_id = dclass_id
                class_id = matched_class_id
                class_name = class_id
                conf = 1.0  # Not available per track, so set to 1.0

                # Draw tracking center
                cv2.circle(img_disp, (cx, cy), 4, (255, 0, 255), -1)

                # Check line crossing (robust for horizontal line)
                current_side = cy - limits[1]  # limits[1] == limits[3] for horizontal
                if track_id not in sheep_data:
                    sheep_data[track_id] = {'previous_side': current_side, 'counted': False}
                else:
                    prev_side = sheep_data[track_id]['previous_side']
                    # Check if sheep crossed the line (from one side to the other)
                    if (prev_side < 0 and current_side >= 0 or prev_side > 0 and current_side <= 0) and not sheep_data[track_id]['counted']:
                        bbox = (x1, y1, w, h)
                        center = (cx, cy)
                        if class_id == 'BIG':
                            total_big_sheep.append(track_id)
                            door_controller.open_big_door()  # 🚪 Open big door, close small door
                            print(f"🐑 BIG sheep #{track_id} → Opening BIG door, closing SMALL door")
                            log_sheep_event(track_id, class_id, class_name, bbox, conf, center, 'BIG_DOOR_OPEN')
                            cv2.line(img_disp, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 3)
                        elif class_id == 'SMALL':
                            total_small_sheep.append(track_id)
                            door_controller.open_small_door()  # 🚪 Open only small door
                            print(f"🐑 SMALL sheep #{track_id} → Opening SMALL door only")
                            log_sheep_event(track_id, class_id, class_name, bbox, conf, center, 'SMALL_DOOR_OPEN')
                            cv2.line(img_disp, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 3)
                        else:
                            print(f"🐑 Unknown sheep class for track {track_id}")
                        sheep_data[track_id]['counted'] = True
                    sheep_data[track_id]['previous_side'] = current_side

                # Optionally, show track ID and class at the center
                cv2.putText(img_disp, f"ID:{track_id} {class_id}", (cx, cy-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 255), 2)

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
            overlay = img_disp.copy()
            cv2.rectangle(overlay, (0, 0), (FRAME_WIDTH, panel_height), (40, 40, 40), -1)
            alpha = 0.8
            img_disp = cv2.addWeighted(overlay, alpha, img_disp, 1 - alpha, 0)


            # --- Data Labels ---
            big_door_status = "OPEN" if door_controller.big_door_open else "CLOSED"
            small_door_status = "OPEN" if door_controller.small_door_open else "CLOSED"

            # Top left alignment for door status
            y_start = 22
            y_gap = 22
            x_left = 18
            # Big sheep count and door (top left)
            cv2.putText(img_disp, f"BIG SHEEP: {len(total_big_sheep)} | DOOR: {big_door_status}", (x_left, y_start), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 255, 0) if big_door_status=="OPEN" else (0, 100, 0), 1)
            # Small sheep count and door (below big)
            cv2.putText(img_disp, f"SMALL SHEEP: {len(total_small_sheep)} | DOOR: {small_door_status}", (x_left, y_start + y_gap), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 165, 255) if small_door_status=="OPEN" else (100, 80, 0), 1)

            # FPS (top right)
            cv2.putText(img_disp, f"FPS: {fps:.1f}", (FRAME_WIDTH - 110, y_start), cv2.FONT_HERSHEY_DUPLEX, 0.65, (255, 255, 0), 1)

            # Instructions (bottom panel)
            bottom_panel_height = 28
            cv2.rectangle(img_disp, (0, FRAME_HEIGHT-bottom_panel_height), (FRAME_WIDTH, FRAME_HEIGHT), (40, 40, 40), -1)
            cv2.putText(img_disp, "Press 'q' to quit | 'b' = open big | 's' = open small | 'n' = close big | 'm' = close small", (16, FRAME_HEIGHT-8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (180, 180, 180), 1)

            # Show and handle keys based on HEADLESS_MODE
            if not HEADLESS_MODE:
                cv2.imshow("Sheep Sorter", img_disp)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('b'):
                    door_controller.open_big_door()
                elif key == ord('s'):
                    door_controller.open_small_door()
                elif key == ord('n'):
                    # Manual close big door
                    if door_controller.big_door_open:
                        print("Manually closing BIG sheep door...")
                        if PI_MODE:
                            door_controller.servo_big.ChangeDutyCycle(door_controller._angle_to_duty(DOOR_CLOSED_ANGLE))
                        door_controller.big_door_open = False
                elif key == ord('m'):
                    # Manual close small door
                    if door_controller.small_door_open:
                        print("Manually closing SMALL sheep door...")
                        if PI_MODE:
                            door_controller.servo_small.ChangeDutyCycle(door_controller._angle_to_duty(DOOR_CLOSED_ANGLE))
                        door_controller.small_door_open = False
                elif key == ord('E'):
                    door_controller.emergency_open_big()
                elif key == ord('e'):
                    door_controller.emergency_open_small()
                elif key == ord('c'):
                    door_controller.emergency_close_all()
            else:
                # Headless Mode: sleep slightly to save CPU cycles
                time.sleep(0.01)
    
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

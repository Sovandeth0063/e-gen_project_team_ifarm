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
import numpy as np
from ultralytics import YOLO
from sort import Sort
import os

# GPIO/Servo pin and timing settings
SERVO_BIG_DOOR_PIN = 17  # BCM pin for big door servo
SERVO_SMALL_DOOR_PIN = 27  # BCM pin for small door servo
SERVO_FREQ = 50  # Hz
DOOR_OPEN_ANGLE = 90
DOOR_CLOSED_ANGLE = 0
DOOR_OPEN_TIME = 3.0  # seconds

# YOLO and camera settings
BASE_DIR = os.path.dirname(__file__)
YOLO_MODEL_PATH = os.path.join(BASE_DIR, "..", "Toy_Sheep_training", "training", "models", "yolov8_toy_sheep", "weights", "best.pt")
VIDEO_PATH = 0  # 0 for webcam, or path to video file
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
PROCESS_EVERY_N_FRAMES = 1

# Line for sheep crossing (x1, y1, x2, y2)
LINE_COORDS = (100, 300, 540, 300)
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
    
    # Initialize door controller
    door_controller = DoorController()
    # Load YOLO model (exactly as in test_yolo.py)
    print(f"Loading YOLOv8 model: {YOLO_MODEL_PATH}")
    model = YOLO(YOLO_MODEL_PATH)
    print("YOLOv8 model loaded")
    CLASS_NAMES = model.names if hasattr(model, 'names') else []
    print(f"Model classes: {CLASS_NAMES}")
    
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
            
            img = cv2.resize(img, (FRAME_WIDTH, FRAME_HEIGHT))
            
            # Detection and bounding box drawing 
            # Use the same inference as test_yolo.py (no conf, imgsz=FRAME_WIDTH for consistency)
            results = model(img, imgsz=FRAME_WIDTH, verbose=False)
            detections = np.empty((0, 5))
            detected_any = False
            sheep_boxes = []  # (x1, y1, x2, y2, conf, area, class_id)
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    label = CLASS_NAMES[cls] if cls < len(CLASS_NAMES) else str(cls)
                    color = (0, 255, 0)
                    area = (x2 - x1) * (y2 - y1)
                    # Draw all detected boxes and labels (like test_yolo.py)
                    cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(img, f"{label} {conf:.1%}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                    print(f"Detected: {label} ({conf:.2f}) at [{x1},{y1},{x2},{y2}] area={area}")
                    # Assign class_id directly from YOLO label
                    if label.lower() == 'big':
                        class_id = 'BIG'
                    elif label.lower() == 'small':
                        class_id = 'SMALL'
                    else:
                        class_id = 'UNKNOWN'
                    detections = np.vstack((detections, [x1, y1, x2, y2, conf]))
                    sheep_boxes.append((x1, y1, x2, y2, conf, area, class_id))
                    detected_any = True
            if not detected_any:
                print("No objects detected in this frame.")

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
            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 0, 255), 3)
            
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
                cv2.circle(img, (cx, cy), 4, (255, 0, 255), -1)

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
                            # log_sheep_event(track_id, class_id, class_name, bbox, conf, center, 'BIG_DOOR_OPEN')
                            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 3)
                        elif class_id == 'SMALL':
                            total_small_sheep.append(track_id)
                            door_controller.open_small_door()  # 🚪 Open only small door
                            print(f"🐑 SMALL sheep #{track_id} → Opening SMALL door only")
                            # log_sheep_event(track_id, class_id, class_name, bbox, conf, center, 'SMALL_DOOR_OPEN')
                            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 3)
                        else:
                            print(f"🐑 Unknown sheep class for track {track_id}")
                        sheep_data[track_id]['counted'] = True
                    sheep_data[track_id]['previous_side'] = current_side

                # Optionally, show track ID and class at the center
                cv2.putText(img, f"ID:{track_id} {class_id}", (cx, cy-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 255), 2)
            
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

            # Top left alignment for door status
            y_start = 22
            y_gap = 22
            x_left = 18
            # Big sheep count and door (top left)
            cv2.putText(img, f"BIG SHEEP: {len(total_big_sheep)} | DOOR: {big_door_status}", (x_left, y_start), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 255, 0) if big_door_status=="OPEN" else (0, 100, 0), 1)
            # Small sheep count and door (below big)
            cv2.putText(img, f"SMALL SHEEP: {len(total_small_sheep)} | DOOR: {small_door_status}", (x_left, y_start + y_gap), cv2.FONT_HERSHEY_DUPLEX, 0.65, (0, 165, 255) if small_door_status=="OPEN" else (100, 80, 0), 1)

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
            elif key == ord('E'):
                door_controller.emergency_open_big()
            elif key == ord('e'):
                door_controller.emergency_open_small()
            elif key == ord('c'):
                door_controller.emergency_close_all()
    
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

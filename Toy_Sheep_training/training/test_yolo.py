"""
Test YOLOv8 Model on Image or Webcam
====================================
This script tests a trained YOLOv8 model on a single image or live webcam feed.
"""

import os
import sys
import cv2
from ultralytics import YOLO

# ======================== CONFIGURATION ========================

# Path to YOLOv8 model (update if needed)
BASE_DIR = os.path.dirname(__file__)
YOLO_MODEL_PATH = os.path.join(BASE_DIR, "models", "yolov8_toy_sheep", "weights", "best.pt")  # Use your trained model

FRAME_WIDTH = 640
FRAME_HEIGHT = 480
CAMERA_INDEX = 0  # 0=main camera, 1=USB webcam


def test_on_image(model, image_path):
    if not os.path.exists(image_path):
        print(f" Image not found: {image_path}")
        return
    image = cv2.imread(image_path)
    results = model(image)
    display = image.copy()
    for r in results:
        boxes = r.boxes
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])
            cls = int(box.cls[0])
            label = model.names[cls] if hasattr(model, 'names') else str(cls)
            color = (0, 255, 0)
            cv2.rectangle(display, (x1, y1), (x2, y2), color, 2)
            cv2.putText(display, f"{label} {conf:.1%}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    cv2.imshow("YOLOv8 Image Test", display)
    print("Press any key to close the image window...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def test_on_webcam(model):
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    if not cap.isOpened():
        print(f" Could not open camera {CAMERA_INDEX}")
        return
    print(f"\n Camera {CAMERA_INDEX} ready! Press 'q' to quit.")
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            results = model(frame)
            display = frame.copy()
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    label = model.names[cls] if hasattr(model, 'names') else str(cls)
                    color = (0, 255, 0)
                    cv2.rectangle(display, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(display, f"{label} {conf:.1%}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            cv2.imshow("YOLOv8 Webcam Test", display)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
    except KeyboardInterrupt:
        print("\nStopped")
    finally:
        cap.release()
        cv2.destroyAllWindows()


def main():
    if not os.path.exists(YOLO_MODEL_PATH):
        print(f" YOLOv8 model not found at: {YOLO_MODEL_PATH}")
        print("   Please train the model first!")
        return
    print(f" Loading YOLOv8 model: {YOLO_MODEL_PATH}")
    model = YOLO(YOLO_MODEL_PATH)
    print(" YOLOv8 model loaded")
    print("\nChoose test mode:")
    print("  1. Test on image")
    print("  2. Test on webcam")
    mode = input("Enter 1 or 2: ").strip()
    if mode == '1':
        image_path = input("Enter image path: ").strip()
        test_on_image(model, image_path)
    elif mode == '2':
        test_on_webcam(model)
    else:
        print("Invalid selection.")


if __name__ == "__main__":
    main()

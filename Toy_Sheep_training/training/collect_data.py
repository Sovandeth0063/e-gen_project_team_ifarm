"""
Data Collection Script for Toy Sheep Classifier
================================================
Capture images of your toy sheep using webcam.

Controls:
    '1' = Save as BIG sheep (light/white/milk)
    '2' = Save as SMALL sheep (dark)
    'q' = Quit
    'c' = Change camera index
"""

import cv2
import os
import time
from datetime import datetime

# ======================== CONFIGURATION ========================

CAMERA_INDEX = 1  # 0=main camera, 1=USB webcam
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
IMAGE_SIZE = (224, 224)  # Size for training

# Data folders
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
BIG_DIR = os.path.join(DATA_DIR, "big")
SMALL_DIR = os.path.join(DATA_DIR, "small")


def ensure_dirs():
    """Create data directories if they don't exist"""
    os.makedirs(BIG_DIR, exist_ok=True)
    os.makedirs(SMALL_DIR, exist_ok=True)
    print(f"📁 Data directories ready:")
    print(f"   BIG:   {BIG_DIR}")
    print(f"   SMALL: {SMALL_DIR}")


def count_images():
    """Count existing images in each class"""
    big_count = len([f for f in os.listdir(BIG_DIR) if f.endswith(('.jpg', '.png'))])
    small_count = len([f for f in os.listdir(SMALL_DIR) if f.endswith(('.jpg', '.png'))])
    return big_count, small_count


def save_image(frame, class_name, folder):
    """Save image with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{class_name}_{timestamp}.jpg"
    filepath = os.path.join(folder, filename)
    
    # Resize for training
    resized = cv2.resize(frame, IMAGE_SIZE)
    cv2.imwrite(filepath, resized)
    
    return filename


def main():
    print("\n" + "="*60)
    print("    📸 TOY SHEEP DATA COLLECTION")
    print("="*60)
    print("\nCapture images of your toy sheep for training.")
    print("\nControls:")
    print("  '1' = Save as BIG sheep (white/milk - light skin)")
    print("  '2' = Save as SMALL sheep (dark skin)")
    print("  'q' = Quit")
    print("  'c' = Change camera")
    print("="*60)
    
    ensure_dirs()
    
    camera_index = CAMERA_INDEX
    cap = cv2.VideoCapture(camera_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    
    if not cap.isOpened():
        print(f"❌ Could not open camera {camera_index}")
        print("   Try changing CAMERA_INDEX in the script")
        return
    
    print(f"\n✅ Camera {camera_index} opened successfully!")
    print("   Position your toy sheep in front of the camera.\n")
    
    big_count, small_count = count_images()
    last_save_time = 0
    flash_until = 0
    flash_color = None
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            display = frame.copy()
            current_time = time.time()
            
            # Flash effect when image saved
            if current_time < flash_until and flash_color:
                overlay = display.copy()
                cv2.rectangle(overlay, (0, 0), (FRAME_WIDTH, FRAME_HEIGHT), flash_color, -1)
                cv2.addWeighted(overlay, 0.3, display, 0.7, 0, display)
            
            # Draw ROI rectangle (center region that will be saved)
            roi_x1 = (FRAME_WIDTH - IMAGE_SIZE[0]) // 2
            roi_y1 = (FRAME_HEIGHT - IMAGE_SIZE[1]) // 2
            roi_x2 = roi_x1 + IMAGE_SIZE[0]
            roi_y2 = roi_y1 + IMAGE_SIZE[1]
            cv2.rectangle(display, (roi_x1, roi_y1), (roi_x2, roi_y2), (0, 255, 255), 2)
            
            # UI
            cv2.rectangle(display, (5, 5), (250, 100), (0, 0, 0), -1)
            cv2.putText(display, f"BIG (1): {big_count} images", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.putText(display, f"SMALL (2): {small_count} images", (10, 55),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
            cv2.putText(display, f"Camera: {camera_index}", (10, 80),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # Instructions
            cv2.putText(display, "Press '1'=BIG, '2'=SMALL, 'q'=Quit", 
                       (10, FRAME_HEIGHT - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Target recommendation
            target = 50
            if big_count < target or small_count < target:
                needed_big = max(0, target - big_count)
                needed_small = max(0, target - small_count)
                cv2.putText(display, f"Target: {target} each | Need: BIG +{needed_big}, SMALL +{needed_small}",
                           (10, FRAME_HEIGHT - 35),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
            else:
                cv2.putText(display, "✓ Enough images! You can train now.",
                           (10, FRAME_HEIGHT - 35),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            cv2.imshow("Data Collection - Toy Sheep", display)
            
            key = cv2.waitKey(1) & 0xFF
            
            # Prevent rapid-fire saves (min 0.3s between saves)
            if current_time - last_save_time < 0.3:
                continue
            
            if key == ord('1'):
                filename = save_image(frame, "big", BIG_DIR)
                big_count += 1
                print(f"✅ Saved BIG: {filename} (Total: {big_count})")
                flash_color = (0, 255, 0)  # Green flash
                flash_until = current_time + 0.2
                last_save_time = current_time
                
            elif key == ord('2'):
                filename = save_image(frame, "small", SMALL_DIR)
                small_count += 1
                print(f"✅ Saved SMALL: {filename} (Total: {small_count})")
                flash_color = (0, 165, 255)  # Orange flash
                flash_until = current_time + 0.2
                last_save_time = current_time
                
            elif key == ord('c'):
                cap.release()
                camera_index = (camera_index + 1) % 3
                cap = cv2.VideoCapture(camera_index)
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
                if cap.isOpened():
                    print(f"📷 Switched to camera {camera_index}")
                else:
                    print(f"❌ Camera {camera_index} not available")
                    camera_index = (camera_index + 1) % 3
                    cap = cv2.VideoCapture(camera_index)
                    
            elif key == ord('q'):
                break
    
    except KeyboardInterrupt:
        print("\nStopped by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        
        big_count, small_count = count_images()
        print(f"\n📊 Data Collection Summary:")
        print(f"   BIG sheep images:   {big_count}")
        print(f"   SMALL sheep images: {small_count}")
        print(f"   Total:              {big_count + small_count}")
        
        if big_count >= 30 and small_count >= 30:
            print(f"\n✅ Ready to train! Run: python hybrid/training/train_model.py")
        else:
            print(f"\n⚠️  Need at least 30 images per class for good results")


if __name__ == "__main__":
    main()

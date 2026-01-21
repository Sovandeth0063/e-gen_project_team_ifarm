import numpy as np
from ultralytics import YOLO
import cv2
import cvzone
import math

# --- Configuration ---
IMAGE_PATH = "test1.png" # <--- **CHANGE THIS**
BIG_SHEEP_CLASSIFICATION_THRESHOLD = 15000 
MAX_DISPLAY_WIDTH = 1000 # Set a maximum width for the display window
MAX_DISPLAY_HEIGHT = 800  # Set a maximum height for the display window

# --- Load Resources ---

# Load image at its original resolution
img = cv2.imread(IMAGE_PATH)
if img is None:
    print(f"Error: Could not load image from {IMAGE_PATH}")
    exit()

# Get the original dimensions of the image
original_height, original_width, _ = img.shape
print(f"Loaded image with original dimensions: {original_width}x{original_height}")

# Load YOLO model
model = YOLO("Models/yolo11m.pt").to("cuda")

# COCO class names (rest of the list omitted for brevity)
classNames = [
                "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat",
                "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
                "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
                "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball", "kite", "baseball bat",
                "baseball glove", "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
                "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange", "broccoli",
                "carrot", "hot dog", "pizza", "donut", "cake", "chair", "sofa", "potted plant", "bed",
                "dining table", "toilet", "tvmonitor", "laptop", "mouse", "remote", "keyboard", "cell phone",
                "microwave", "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors",
                "teddy bear", "hair drier", "toothbrush"
            ]

# --- Detection and Classification ---

total_sheep_count = 0
totalBigSheep = 0
totalSmallSheep = 0

# Run the model on the full, original image
results = model(img, stream=False) 

# Process results
for r in results:
    for box in r.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        w, h = x2 - x1, y2 - y1
        conf = math.ceil(box.conf[0] * 100) / 100
        cls = int(box.cls[0])
        currentClass = classNames[cls]

        if currentClass == "sheep" and conf > 0.1:
            total_sheep_count += 1
            
            # 1. Draw the Bounding Box
            cvzone.cornerRect(img, (x1, y1, w, h), l=9, rt=2, colorR=(255, 0, 255))
            
            # 2. Classification Logic: Size check
            bbox_height = h
            bbox_area = w * h
            image_total_area = original_width * original_height
            normalized_area = (bbox_area / image_total_area) if image_total_area > 0 else 0
            
            classification_score = (1 * bbox_height) + (1 * bbox_area) + (100000 * normalized_area)
            
            # 3. Determine and Display Class/Size Label
            size_label = ""
            if classification_score > BIG_SHEEP_CLASSIFICATION_THRESHOLD:
                totalBigSheep += 1
                size_label = "Big"
                text_color = (0, 255, 0) # Green
            else:
                totalSmallSheep += 1
                size_label = "Small"
                text_color = (0, 165, 255) # Orange

            display_text = f'{size_label} {currentClass} {conf}'
            cvzone.putTextRect(img, display_text, (max(0, x1), max(35, y1)), 
                               scale=2, thickness=2, offset=10, 
                               colorR=text_color, colorT=(255, 255, 255)) 

# --- Display Results ---

# Display counts on the image
font = cv2.FONT_HERSHEY_PLAIN
# ... (Count display code remains the same) ...
cv2.putText(img, f"Total Sheep: {total_sheep_count}", (50, 50), font, 3, (0, 0, 0), 5) 
cv2.putText(img, f"Total Sheep: {total_sheep_count}", (50, 50), font, 3, (255, 255, 255), 3) 
cv2.putText(img, f"Big Sheep: {totalBigSheep}", (50, 100), font, 3, (0, 0, 0), 5)
cv2.putText(img, f"Big Sheep: {totalBigSheep}", (50, 100), font, 3, (0, 255, 0), 3) 
cv2.putText(img, f"Small Sheep: {totalSmallSheep}", (50, 150), font, 3, (0, 0, 0), 5)
cv2.putText(img, f"Small Sheep: {totalSmallSheep}", (50, 150), font, 3, (0, 165, 255), 3) 

print(f"Total Big Sheep: {totalBigSheep}, Total Small Sheep: {totalSmallSheep}")

# --- New: Conditional Resize for Display ---

# Calculate the new dimensions while maintaining aspect ratio
display_img = img.copy()
scale_w = MAX_DISPLAY_WIDTH / original_width
scale_h = MAX_DISPLAY_HEIGHT / original_height
scale = min(scale_w, scale_h)

# Only resize if the image is larger than the max display size
if scale < 1:
    new_width = int(original_width * scale)
    new_height = int(original_height * scale)
    display_img = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_AREA)

# Show the resulting image
cv2.imshow("Image Detection Results (Resized for Display)", display_img)
cv2.waitKey(0) 
cv2.destroyAllWindows()
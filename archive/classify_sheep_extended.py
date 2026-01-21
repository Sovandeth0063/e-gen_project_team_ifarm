import numpy as np
from ultralytics import YOLO
import cv2
import cvzone
import math
from sort import Sort


# a function that gets two points and returns the line equation
def line_equation(p1, p2):
    # p1 = (x1, y1), p2 = (x2, y2)
    x1, y1 = p1
    x2, y2 = p2
    # Line equation: Ax + By + C = 0
    A = y2 - y1
    B = x1 - x2
    C = -A * x1 - B * y1
    return A, B, C

# a function that gets a point and a line equation and returns the side of the point
def point_on_one_side(point, A, B, C):
    x, y = point
    return A * x + B * y + C

# Load video
cap = cv2.VideoCapture("Videos/sheep4.MOV")
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Load YOLO model
model = YOLO("Models/yolo11m.pt").to("cuda")
 

# COCO class names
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

# Load mask image
mask = cv2.imread("Masks/Mask4.png")
mask_height, mask_width, _ = mask.shape


# Initialize SORT tracker
tracker = Sort(max_age=20, min_hits=3, iou_threshold=0.3) # Intersection over Union Treshold

# Line crossing limits
# Shorter line, centered on the original path (maintains the slope)
x1 = 380
y1 = 320
x2 = 880  # mask_width - 320
y2 = 580  # Adjusted downward proportionally

limits = [x1, y1, x2, y2]
totalBigSheep = []
totalSmallSheep =[]

# Threshold for a sheep to be considered "big" based on the new classification score.
# This value will likely need tuning based on observation.
BIG_SHEEP_CLASSIFICATION_THRESHOLD = 15000  # Example value, requires tuning

freeze_frame = False
img_frozen = None

# Calculate line equation coefficients
A, B, C = line_equation((limits[0], limits[1]), (limits[2], limits[3]))

# Dictionary to store sheep data: {id: {'previous_side': int, 'counted': bool}}
sheep_data = {}


# main loop
while True:
    if not freeze_frame:
        success, img = cap.read()
        if not success:
            break
        img_frozen = img.copy()
    else:
        img = img_frozen

    if img is None: # Handle case where video might end while frozen or initial read fails
        break

    img = cv2.resize(img, (mask_width, mask_height))
    imgRegion = cv2.bitwise_and(img, mask) # set the region of interest
    # imgGraphics = cv2.imread("car_counting/graphics.png", cv2.IMREAD_UNCHANGED)
    # img = cvzone.overlayPNG(img, imgGraphics, (0, 0))

    results = model(imgRegion, stream=True)
    detections = np.empty((0, 6))


    # get the data from the model
    for r in results:
        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            w, h = x2 - x1, y2 - y1
            conf = math.ceil(box.conf[0] * 100) / 100
            cls = int(box.cls[0])
            currentClass = classNames[cls]

            if currentClass in ["sheep"] and conf > 0.1:
                currentArray = np.array([x1, y1, x2, y2, conf, cls])
                detections = np.vstack((detections, currentArray))
    
    # update the tracker with the new detections
    resultsTracker = tracker.update(detections[:, :5])

    cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 0, 255), 5)


    # get the data from the tracker
    for result in resultsTracker:
        x1, y1, x2, y2, id = map(int, result)
        w, h = x2 - x1, y2 - y1  # Fixed: was y2 - h, should be y2 - y1
        cvzone.cornerRect(img, (x1, y1, w, h), l=9, rt=2, colorR=(255, 0, 255))
        cvzone.putTextRect(img, f' {int(id)}', (max(0, x1), max(35, y1)), scale=2, thickness=2, offset=10)

        cx, cy = x1 + w // 2, y1 + h // 2
        cv2.circle(img, (cx, cy), 5, (255, 0, 255), cv2.FILLED)

        current_side = point_on_one_side((cx, cy), A, B, C)

        if id not in sheep_data:
            sheep_data[id] = {'previous_side': current_side, 'counted': False}
        else:
            # Check if the sheep crossed the line and was not already counted
            if sheep_data[id]['previous_side'] * current_side < 0 and not sheep_data[id]['counted']:
                # New classification features:
                bbox_height = h
                bbox_area = w * h
                image_total_area = mask_width * mask_height
                # Avoid division by zero if image_total_area is 0 (shouldn't happen with valid masks)
                normalized_area = (bbox_area / image_total_area) if image_total_area > 0 else 0

                # Combine features for a classification score.
                # The weights (1, 1, 100000) are arbitrary and need tuning.
                # Multiplying normalized_area to bring it into a similar scale as pixel values.
                classification_score = (1 * bbox_height) + (1 * bbox_area) + (100000 * normalized_area)

                if currentClass == "sheep": # Ensure we are counting sheep
                    if classification_score > BIG_SHEEP_CLASSIFICATION_THRESHOLD:
                        if id not in totalBigSheep:
                            totalBigSheep.append(id)
                            sheep_data[id]['counted'] = True
                            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 5)
                    else:
                        if id not in totalSmallSheep:
                            totalSmallSheep.append(id)
                            sheep_data[id]['counted'] = True
                            cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (0, 255, 0), 5)
            sheep_data[id]['previous_side'] = current_side # Update previous side for next frame
    
    # display the number of big and small sheeps
    cv2.putText(img, f"Big Sheep: {len(totalBigSheep)}", (50, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)
    cv2.putText(img, f"Small Sheep: {len(totalSmallSheep)}", (50, 100), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)
    print(f"Total Big Sheep: {len(totalBigSheep)}, Total Small Sheep: {len(totalSmallSheep)}")

    cv2.imshow("Image", img)

    key = cv2.waitKey(1) & 0xFF


    # key listeners
    if key == ord('q'):# quit
        break
    elif key == ord('1'):# freeze frame
        freeze_frame = not freeze_frame
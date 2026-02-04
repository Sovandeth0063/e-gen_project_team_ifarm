import os
import shutil

# Paths
BASE = os.path.dirname(__file__)
YOLO_DATA = os.path.join(BASE, "yolo_data")
BIG = os.path.join(YOLO_DATA, "big_sheep")
SMALL = os.path.join(YOLO_DATA, "small_sheep")

# Output folders
IMG_TRAIN = os.path.join(YOLO_DATA, "images", "train")
IMG_VAL = os.path.join(YOLO_DATA, "images", "val")
LBL_TRAIN = os.path.join(YOLO_DATA, "labels", "train")
LBL_VAL = os.path.join(YOLO_DATA, "labels", "val")

# Create output dirs
for d in [IMG_TRAIN, IMG_VAL, LBL_TRAIN, LBL_VAL]:
    os.makedirs(d, exist_ok=True)

def merge_split(src_img_dirs, src_lbl_dirs, dst_img, dst_lbl):
    for src_img, src_lbl in zip(src_img_dirs, src_lbl_dirs):
        for f in os.listdir(src_img):
            if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                shutil.copy2(os.path.join(src_img, f), dst_img)
        for f in os.listdir(src_lbl):
            if f.lower().endswith('.txt'):
                shutil.copy2(os.path.join(src_lbl, f), dst_lbl)

# Merge train
merge_split(
    [os.path.join(BIG, 'train', 'images'), os.path.join(SMALL, 'train', 'images')],
    [os.path.join(BIG, 'train', 'labels'), os.path.join(SMALL, 'train', 'labels')],
    IMG_TRAIN, LBL_TRAIN)
# Merge val
merge_split(
    [os.path.join(BIG, 'valid', 'images'), os.path.join(SMALL, 'valid', 'images')],
    [os.path.join(BIG, 'valid', 'labels'), os.path.join(SMALL, 'valid', 'labels')],
    IMG_VAL, LBL_VAL)

print('YOLO data merged and ready!')

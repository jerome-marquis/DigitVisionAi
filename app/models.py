from ultralytics import YOLO
from app.settings import YOLO_WINDOW_MODEL, YOLO_DIGITS_MODEL

if not YOLO_WINDOW_MODEL or not YOLO_DIGITS_MODEL:
    raise RuntimeError("YOLO model paths are not defined")

window_model = YOLO(YOLO_WINDOW_MODEL)
digits_model = YOLO(YOLO_DIGITS_MODEL)
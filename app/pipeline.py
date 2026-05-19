import statistics
from app.models import window_model, digits_model
from app.settings import (
    CONF_WINDOW,
    CONF_DIGITS,
    IOU,
    EXPECTED_DIGITS,
    CLUSTER_GAP_RATIO,
)

CLASS_TO_DIGIT = {i: str(i) for i in range(10)}

def read_meter(img):
    r_win = window_model(img, conf=CONF_WINDOW, iou=IOU, verbose=False)[0]
    if not r_win.boxes:
        return None

    best = max(r_win.boxes, key=lambda b: float(b.conf[0]))
    x1, y1, x2, y2 = map(int, best.xyxy[0])
    window = img[y1:y2, x1:x2]

    r_digits = digits_model(window, conf=CONF_DIGITS, iou=IOU, verbose=False)[0]
    if not r_digits.boxes:
        return None

    raw = []
    for b in r_digits.boxes:
        x1, y1, x2, y2 = map(int, b.xyxy[0])
        digit = CLASS_TO_DIGIT[int(b.cls[0])]
        conf = float(b.conf[0])
        raw.append((x1, y1, x2, y2, digit, conf))

    raw.sort(key=lambda b: (b[0] + b[2]) / 2)
    centers = [(b[0] + b[2]) / 2 for b in raw]

    groups = []
    if len(raw) == 1:
        groups = [raw]
    else:
        gaps = [centers[i + 1] - centers[i] for i in range(len(centers) - 1)]
        base_gap = statistics.median(gaps)

        current = [raw[0]]
        for i in range(1, len(raw)):
            if centers[i] - centers[i - 1] < base_gap * CLUSTER_GAP_RATIO:
                current.append(raw[i])
            else:
                groups.append(current)
                current = [raw[i]]
        groups.append(current)

    boxes = [max(g, key=lambda b: b[5]) for g in groups]
    boxes.sort(key=lambda b: b[0])
    boxes = boxes[:EXPECTED_DIGITS]

    digits = "".join(b[4] for b in boxes)
    liters = int(digits[:4]) * 1000 + int(digits[4:])

    return {
        "digits": digits,
        "liters": liters,
    }
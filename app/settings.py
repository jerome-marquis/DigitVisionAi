import os

def env(name, default=None, cast=str):
    value = os.getenv(name, default)
    return cast(value) if value is not None else value

# API
API_HOST = env("API_HOST", "0.0.0.0")
API_PORT = env("API_PORT", 8000, int)

# Models
YOLO_WINDOW_MODEL = env("YOLO_WINDOW_MODEL")
YOLO_DIGITS_MODEL = env("YOLO_DIGITS_MODEL")

# Inference
CONF_WINDOW = env("CONF_WINDOW", 0.25, float)
CONF_DIGITS = env("CONF_DIGITS", 0.25, float)
IOU = env("IOU", 0.3, float)
EXPECTED_DIGITS = env("EXPECTED_DIGITS", 7, int)
CLUSTER_GAP_RATIO = env("CLUSTER_GAP_RATIO", 0.6, float)
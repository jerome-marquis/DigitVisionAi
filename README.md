# digit-vision-ai

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Container](https://img.shields.io/badge/container-GHCR-blue)](https://ghcr.io/jerome-marquis/digitvisionai)
[![License](https://img.shields.io/badge/license-Custom-blue)](#license)

digit-vision-ai is a lightweight HTTP inference service for reading a water meter image with local YOLO models. It detects the meter window, recognizes the digit boxes, reconstructs the expected digit sequence, and returns the meter value in liters.

The service is intended to run headless in Docker as the local AI component of a self-hosted water meter integration.

## Full Integration Guide

A complete guide is available for the full Home Assistant water meter integration:

- ESP32-CAM setup
- MQTT integration
- Home Assistant configuration
- AI-based meter reading pipeline
- Docker deployment
- YOLO `.pt` model downloads

https://jerome-marquis.ch/projects/watermeter

## Features

- Exposes a FastAPI endpoint for image uploads.
- Uses one YOLO model to detect the meter window.
- Uses a second YOLO model to detect digits inside the meter window.
- Groups overlapping digit detections and keeps the highest-confidence digit per group.
- Returns both the detected digit string and computed liter value.
- Configurable model paths, confidence thresholds, IOU threshold, expected digit count, and clustering behavior through environment variables.
- Runs as a minimal Python 3.12 Docker container.

## Quick Start

Install dependencies and provide paths to the two YOLO model files:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

export YOLO_WINDOW_MODEL="./models/window.pt"
export YOLO_DIGITS_MODEL="./models/digits.pt"

python -m app.main
```

The API listens on `0.0.0.0:8000` by default.

## Docker Usage

Docker images are published through GitHub Container Registry.

```bash
docker pull ghcr.io/jerome-marquis/digitvisionai:latest
```

Run the service with mounted model files:

```bash
docker run -d \
  --name digit-vision-ai \
  --restart unless-stopped \
  -p 8000:8000 \
  -v "$PWD/models:/models:ro" \
  -e YOLO_WINDOW_MODEL="/models/window.pt" \
  -e YOLO_DIGITS_MODEL="/models/digits.pt" \
  ghcr.io/jerome-marquis/digitvisionai:latest
```

Use version tags such as `v1.0.0` when you want an immutable release image:

```bash
docker pull ghcr.io/jerome-marquis/digitvisionai:v1.0.0
```

## Docker Compose

```yaml
services:
  digit-vision-ai:
    image: ghcr.io/jerome-marquis/digitvisionai:latest
    container_name: digit-vision-ai
    restart: unless-stopped
    ports:
      - "8000:8000"
    volumes:
      - ./models:/models:ro
    environment:
      YOLO_WINDOW_MODEL: "/models/window.pt"
      YOLO_DIGITS_MODEL: "/models/digits.pt"
      CONF_WINDOW: "0.25"
      CONF_DIGITS: "0.25"
      IOU: "0.3"
      EXPECTED_DIGITS: "7"
```

## Configuration

digit-vision-ai is configured with environment variables.

| Variable | Default | Description |
| --- | --- | --- |
| `API_HOST` | `0.0.0.0` | Host used by Uvicorn when running `python -m app.main`. |
| `API_PORT` | `8000` | Port used by Uvicorn when running `python -m app.main`. |
| `YOLO_WINDOW_MODEL` | unset | Required path to the YOLO model that detects the meter window. |
| `YOLO_DIGITS_MODEL` | unset | Required path to the YOLO model that detects digits. |
| `CONF_WINDOW` | `0.25` | Confidence threshold for meter window detection. |
| `CONF_DIGITS` | `0.25` | Confidence threshold for digit detection. |
| `IOU` | `0.3` | IOU threshold passed to YOLO inference. |
| `EXPECTED_DIGITS` | `7` | Maximum number of digit groups used to compute the reading. |
| `CLUSTER_GAP_RATIO` | `0.6` | Gap ratio used when grouping close digit detections. |

Both model variables are required. The application fails at startup if either model path is missing.

## API Usage

### `POST /read`

Upload an image as multipart form data using the field name `file`.

```bash
curl -X POST "http://localhost:8000/read" \
  -F "file=@snapshot.jpg"
```

Successful response:

```json
{
  "digits": "1234567",
  "liters": 1234567
}
```

Error responses:

| Status | Reason |
| ---: | --- |
| `400` | The uploaded file is not a valid image. |
| `422` | The meter window or digits could not be detected. |

## Development and Build from Source

Build the Docker image locally:

```bash
docker build -t digit-vision-ai:local .
```

Run the local image:

```bash
docker run --rm \
  -p 8000:8000 \
  -v "$PWD/models:/models:ro" \
  -e YOLO_WINDOW_MODEL="/models/window.pt" \
  -e YOLO_DIGITS_MODEL="/models/digits.pt" \
  digit-vision-ai:local
```

Run the application directly:

```bash
YOLO_WINDOW_MODEL="./models/window.pt" \
YOLO_DIGITS_MODEL="./models/digits.pt" \
python -m app.main
```

## Repository Structure

```text
.
|-- app/
|   |-- main.py       # FastAPI application and /read endpoint
|   |-- models.py     # YOLO model loading
|   |-- pipeline.py   # Meter window and digit reading pipeline
|   |-- schemas.py    # API response models
|   `-- settings.py   # Environment-based configuration
|-- Dockerfile
`-- requirements.txt
```

## License

See `LICENSE.txt` for details.

import cv2
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException

from app.pipeline import read_meter
from app.schemas import ReadResponse
from app.settings import API_HOST, API_PORT

app = FastAPI()

@app.post("/read", response_model=ReadResponse)
async def read(file: UploadFile = File(...)):
    data = await file.read()
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)

    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image")

    result = read_meter(img)
    if result is None:
        raise HTTPException(status_code=422, detail="Digits not detected")

    return result


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=API_HOST, port=API_PORT)

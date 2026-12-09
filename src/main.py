#!/usr/bin/env python3

import uvicorn
import joblib
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from pathlib import Path

from src.config.paths import PATH_TO_MODELS
from src.models.predict import classify_traffic

app = FastAPI()

# the file is an attack if at least this share of its flows is classified as attack
ATTACK_SHARE_THRESHOLD = 0.05

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

model = joblib.load(PATH_TO_MODELS / "model.joblib")

@app.get("/")
def root():
    return FileResponse(STATIC_DIR / "index.html")

@app.post("/predict")
def predict(file: UploadFile = File(...)):
    try:
        # file goes through prepare_file inside classify_traffic
        predictions, probabilities = classify_traffic(model, file.file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # one verdict for the whole file: share of flows that the model considers an attack
    is_attack_flow = probabilities >= 0.5
    attack_share = float(np.mean(is_attack_flow))

    # share of attacks in up to 60 equal slices of the file (the strip on the page)
    parts = np.array_split(is_attack_flow, min(60, len(is_attack_flow)))
    timeline = [round(float(part.mean()), 3) for part in parts]

    return {
        "is_attack": attack_share >= ATTACK_SHARE_THRESHOLD,
        "probability": attack_share,
        "flows": int(len(is_attack_flow)),
        "attack_flows": int(is_attack_flow.sum()),
        "timeline": timeline,
    }

if __name__ == "__main__":
    uvicorn.run("src.main:app", reload=True)
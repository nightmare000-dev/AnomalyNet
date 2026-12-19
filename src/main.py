#!/usr/bin/env python3

import os
from collections import Counter

import uvicorn
import joblib
import numpy as np
from fastapi import BackgroundTasks, FastAPI, File, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from loguru import logger

from pathlib import Path

from src.config.logger import setup_logger
from src.config.paths import PATH_TO_MODELS
from src.models.predict import classify_traffic
from src.notifier import send_attack_alert

# console + file logs/app.log
setup_logger(os.getenv("LOG_LEVEL", "INFO"))

app = FastAPI()

# the file is an attack if at least this share of its flows is classified as attack
ATTACK_SHARE_THRESHOLD = 0.05

# labels of the normal traffic (the same as in predict.py)
BENIGN_NAMES = ("BENIGN", "NORMAL", "0")

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

logger.info("Loading model")
model = joblib.load(PATH_TO_MODELS / "model.joblib")
logger.info("Model is loaded")

@app.get("/")
def root():
    return FileResponse(STATIC_DIR / "index.html")

@app.post("/predict")
def predict(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    logger.info("File received: {}", file.filename)

    try:
        # file goes through prepare_file inside classify_traffic
        predictions, probabilities = classify_traffic(model, file.file)
    except ValueError as e:
        logger.warning("File {} was rejected: {}", file.filename, e)
        raise HTTPException(status_code=400, detail=str(e))

    # one verdict for the whole file: share of flows that the model considers an attack
    is_attack_flow = probabilities >= 0.5
    flows = int(len(is_attack_flow))
    attack_flows = int(is_attack_flow.sum())
    attack_share = float(np.mean(is_attack_flow))
    is_attack = attack_share >= ATTACK_SHARE_THRESHOLD

    # share of attacks in up to 60 equal slices of the file (the strip on the page)
    parts = np.array_split(is_attack_flow, min(60, len(is_attack_flow)))
    timeline = [round(float(part.mean()), 3) for part in parts]

    logger.info(
        "File {}: flows={}, attack_flows={} ({:.1%}), verdict={}",
        file.filename, flows, attack_flows, attack_share, "ATTACK" if is_attack else "normal"
    )

    if is_attack:
        # which attacks the model has found and how many flows of each type
        attack_types = Counter(
            str(label).strip()
            for label, flag in zip(predictions, is_attack_flow)
            if flag and str(label).strip().upper() not in BENIGN_NAMES
        )
        # where in the file the attack flows start and end, in percent of the rows
        attack_index = np.flatnonzero(is_attack_flow)
        attack_span = [
            int(attack_index[0] / flows * 100),
            int(np.ceil((attack_index[-1] + 1) / flows * 100)),
        ]

        # the message is sent after the response, so the page does not wait for Telegram
        background_tasks.add_task(send_attack_alert, {
            "file_name": file.filename,
            "flows": flows,
            "attack_flows": attack_flows,
            "attack_share": attack_share,
            "confidence": float(probabilities[is_attack_flow].mean()),
            "attack_span": attack_span,
            "attack_types": dict(attack_types.most_common()),
        })

    return {
        "is_attack": is_attack,
        "probability": attack_share,
        "flows": flows,
        "attack_flows": attack_flows,
        "timeline": timeline,
    }

if __name__ == "__main__":
    uvicorn.run("src.main:app", reload=True)

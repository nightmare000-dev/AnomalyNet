#!/usr/bin/env python3
import joblib

import pandas as pd

from src.config.paths import PATH_TO_MODELS, PATH_TO_RAW, PATH_TO_PROCESSED

model = joblib.load(PATH_TO_MODELS / "model.joblib")

X_new = pd.read_csv(PATH_TO_PROCESSED / "prepared_dataset.csv")
X_new = X_new.drop(columns=[" Label"])

predictions = model.predict(X_new)

X_new["prediction"] = predictions

print("Done:", predictions[:5])
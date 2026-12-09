#!/usr/bin/env python3
import joblib

import pandas as pd

from src.config.paths import PATH_TO_MODELS, PATH_TO_RAW, PATH_TO_PROCESSED
from src.data.prepare import prepare_file

# load model
# model = joblib.load(PATH_TO_MODELS / "model.joblib")

def classify_traffic(model, filename=PATH_TO_PROCESSED / "test.csv"):

    # read csv, prepare it and drop the tag column
    X_new = prepare_file(filename, save_to=None)
    X_new = X_new.drop(columns=[" Label"], errors="ignore")

    # keep only the columns (and their order) that the model was trained on
    missing = [col for col in model.feature_names_in_ if col not in X_new.columns]
    if missing:
        raise ValueError(f"В файле не хватает столбцов: {missing[:5]}")
    X_new = X_new[list(model.feature_names_in_)]

    if X_new.empty:
        raise ValueError("В файле не осталось подходящих строк после очистки")

    # make a precision
    predictions = model.predict(X_new)
    probability = model.predict_proba(X_new)

    # probability of attack = 1 - probability of the normal traffic class
    benign = [i for i, c in enumerate(model.classes_)
              if str(c).strip().upper() in ("BENIGN", "NORMAL", "0")]
    if not benign:
        raise ValueError("Не найден класс нормального трафика (BENIGN)")
    attack_probability = 1 - probability[:, benign].sum(axis=1)

    return predictions, attack_probability


if __name__ == "__main__":
    predictions, attack_probability = classify_traffic(model)
    print(predictions)
    print(attack_probability)
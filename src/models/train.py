#!/usr/bin/env python3
from pathlib import Path
import json
import joblib

from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.ensemble import RandomForestClassifier
import pandas as pd
from sklearn.model_selection import train_test_split

from src.config.paths import PATH_TO_PROJECT, PATH_TO_MODELS, PATH_TO_PROCESSED
from src.data.prepare import prepare_file

df = pd.read_csv(PATH_TO_PROCESSED / "prepared_dataset.csv")

X = df.drop(columns=" Label")
y = df[" Label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# create model
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=20,
    random_state=42,
    n_jobs=-1,
)

# teach model
model.fit(X_train, y_train)
prediction = model.predict(X_test)
accuracy = accuracy_score(y_test, prediction)
classification = classification_report(y_test, prediction)

print("Accuracy:", accuracy)
print("\nClassification report:")
print(classification)

joblib.dump(model, PATH_TO_MODELS / "model.joblib")

metadata = {
    "model_type": "RandomForestClassifier",
    "n_estimators": 100,
    "features": X_train.columns.tolist(),
    "target": "CLASS_LABEL",
    "train_size": len(X_train),
    "test_accuracy": float(accuracy_score(y_test, prediction))
}

with open(PATH_TO_MODELS / "metadata.json", "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=4, ensure_ascii=False)

print("\nModel and metadata are saved.")
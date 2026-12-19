from pathlib import Path

PATH_TO_PROJECT = Path(__file__).resolve().parents[2]

PATH_TO_DATA = PATH_TO_PROJECT / "data"
PATH_TO_RAW = PATH_TO_DATA / "raw"
PATH_TO_PROCESSED = PATH_TO_DATA / "processed"

PATH_TO_MODELS = PATH_TO_PROJECT / "models"

PATH_TO_LOGS = PATH_TO_PROJECT / "logs"

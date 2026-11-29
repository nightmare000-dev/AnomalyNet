from pathlib import Path

PATH_TO_PROJECT = Path(__file__).resolve().parents[2]

PATH_TO_DATA = PATH_TO_PROJECT / "data"
PATH_TO_RAW = PATH_TO_DATA / "raw"
PATH_TO_PROCESSED = PATH_TO_DATA / "processed"
PATH_TO_DATASET = PATH_TO_PROCESSED / "Friday-WorkingHours-Afternoon-DDos-Processed.pcap_ISCX.csv"
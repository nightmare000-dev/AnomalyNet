#!/usr/bin/env python3

import pandas as pd
import numpy as np

from pathlib import Path

from src.config.paths import PATH_TO_PROCESSED, PATH_TO_RAW

def prepare_file(filename: str | Path) -> None:
    df = pd.read_csv(filename) # read file

    # replace infinity values to gaps
    df = df.replace([np.inf, -np.inf], np.nan)
    # drop gaps
    df = df.dropna()
    # drop dublicates
    df = df.drop_duplicates()
    # find 'id' columns and drop it
    if "id" in df.columns: df = df.drop(columns=['id'])

    # save prepared file
    df.to_csv(PATH_TO_PROCESSED / "prepared_dataset.csv", index=False)

if __name__ == "__main__":
    prepare_file(PATH_TO_RAW / "all_in_one.csv")
#!/usr/bin/env python3

import pandas as pd
import numpy as np

from pathlib import Path
from typing import BinaryIO

from src.config.paths import PATH_TO_PROCESSED, PATH_TO_RAW

def prepare_file(
    filename: str | Path | BinaryIO,
    save_to: Path | None = PATH_TO_PROCESSED / "prepared_dataset.csv"
) -> pd.DataFrame:
    df = pd.read_csv(filename) # read file

    # replace infinity values to gaps
    df = df.replace([np.inf, -np.inf], np.nan)
    # drop gaps
    df = df.dropna()
    # drop dublicates
    df = df.drop_duplicates()
    # find 'id' columns and drop it
    if "id" in df.columns: df = df.drop(columns=['id'])

    # save prepared file (skip it when save_to is None, e.g. for uploaded files)
    if save_to is not None:
        df.to_csv(save_to, index=False)

    return df

if __name__ == "__main__":
    prepare_file(PATH_TO_RAW / "all_in_one.csv")
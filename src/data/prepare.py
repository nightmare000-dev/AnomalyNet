#!/usr/bin/env python3

import pandas as pd
from pathlib import Path

def prepare_file(filename: str | Path) -> pd.DataFrame:
    df = pd.read_csv(filename)

    df = df.dropna()
    df = df.drop_duplicates()
    if "id" in df.columns: df = df.drop(columns=['id'])

    return df



import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

import numpy as np
import pandas as pd
from backend.config import DIABETES_DATA_CSV, HEART_DATA_CSV

DATA_DIR = os.path.dirname(DIABETES_DATA_CSV)


def ensure_data_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


def cleanup_zeros(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    df = df.copy()
    for column in columns:
        median = df.loc[df[column] > 0, column].median()
        df[column] = df[column].replace(0, np.nan).fillna(median)
    return df


def load_diabetes_data() -> pd.DataFrame:
    from data.download_data import download_datasets
    ensure_data_dir()
    download_datasets()
    df = pd.read_csv(DIABETES_DATA_CSV)
    columns = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    return cleanup_zeros(df, columns)


def load_heart_data() -> pd.DataFrame:
    from data.download_data import download_datasets
    ensure_data_dir()
    download_datasets()
    df = pd.read_csv(HEART_DATA_CSV)
    return df.dropna()


def describe_dataset(df: pd.DataFrame) -> dict:
    return df.describe(include="all").to_dict()

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

import requests
from backend.config import DIABETES_DATA_URL, HEART_DATA_URL, DIABETES_DATA_CSV, HEART_DATA_CSV


def ensure_data_dir() -> None:
    os.makedirs(os.path.dirname(DIABETES_DATA_CSV), exist_ok=True)


def download_file(url: str, path: str) -> None:
    response = requests.get(url, stream=True, timeout=30)
    response.raise_for_status()
    with open(path, "wb") as fp:
        for chunk in response.iter_content(chunk_size=8192):
            fp.write(chunk)


def download_datasets() -> None:
    ensure_data_dir()
    if not os.path.exists(DIABETES_DATA_CSV):
        print(f"Downloading diabetes dataset to {DIABETES_DATA_CSV}")
        download_file(DIABETES_DATA_URL, DIABETES_DATA_CSV)
    else:
        print("Diabetes dataset already available.")

    if not os.path.exists(HEART_DATA_CSV):
        print(f"Downloading heart disease dataset to {HEART_DATA_CSV}")
        download_file(HEART_DATA_URL, HEART_DATA_CSV)
    else:
        print("Heart disease dataset already available.")


if __name__ == "__main__":
    download_datasets()

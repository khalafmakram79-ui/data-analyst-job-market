"""Fetch the raw data for this project.

Source: the Kaggle dataset "Data Analyst Jobs"
(https://www.kaggle.com/datasets/andrewmvd/data-analyst-jobs), published by
Larxel (andrewmvd) from an original scrape by picklesueat.

Kaggle reports no licence for this dataset ("License was not specified at the
source"), so the raw file is not redistributed in this repository. What the
repository ships is aggregate output: counts, medians, shares and charts.

This script uses the official Kaggle route only, or a file you already have:

  1. data/raw/DataAnalyst.csv, if you downloaded it from Kaggle yourself
  2. the Kaggle API, when KAGGLE_USERNAME and KAGGLE_KEY are set in the
     environment (kaggle.com/settings -> Create New Token)

There is no mirror fallback: the only source this project points at is Kaggle.

Usage:
    python fetch_data.py
"""
import base64
import io
import os
import zipfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import pandas as pd

KAGGLE_SLUG = "andrewmvd/data-analyst-jobs"
EXPECTED_ROWS = 2253
EXPECTED_COLS = 16

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "data" / "raw" / "DataAnalyst.csv"


def verify(path: Path) -> None:
    df = pd.read_csv(path)
    shape = (df.shape[0], df.shape[1])
    if shape != (EXPECTED_ROWS, EXPECTED_COLS):
        raise SystemExit(f"unexpected shape {shape}, expected {(EXPECTED_ROWS, EXPECTED_COLS)}")
    print(f"ok: {shape[0]:,} rows x {shape[1]} columns -> {path}")


def from_kaggle() -> bool:
    """Download through the Kaggle API when credentials are in the environment."""
    user = os.environ.get("KAGGLE_USERNAME")
    key = os.environ.get("KAGGLE_KEY")
    if not (user and key):
        return False
    token = base64.b64encode(f"{user}:{key}".encode()).decode()
    url = f"https://www.kaggle.com/api/v1/datasets/download/{KAGGLE_SLUG}"
    print("downloading from the Kaggle API")
    req = Request(url, headers={"Authorization": f"Basic {token}", "User-Agent": "portfolio-fetch/1.0"})
    try:
        with urlopen(req, timeout=300) as resp:
            blob = resp.read()
    except (HTTPError, URLError) as exc:
        print(f"  Kaggle API download failed: {exc}")
        return False
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        csvs = [n for n in archive.namelist() if n.lower().endswith(".csv")]
        if not csvs:
            print("  no CSV inside the Kaggle archive")
            return False
        DEST.write_bytes(archive.read(csvs[0]))
    return True


def main() -> None:
    DEST.parent.mkdir(parents=True, exist_ok=True)

    if DEST.exists():
        print(f"using the file already at {DEST}")
        verify(DEST)
        return

    if from_kaggle():
        verify(DEST)
        return

    raise SystemExit(
        "No data file and no Kaggle credentials.\n"
        "Download the dataset from https://www.kaggle.com/datasets/andrewmvd/data-analyst-jobs\n"
        f"and save the CSV as {DEST}, or export KAGGLE_USERNAME and KAGGLE_KEY and run this again."
    )


if __name__ == "__main__":
    main()

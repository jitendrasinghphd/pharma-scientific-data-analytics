import pandas as pd
import logging
import hashlib
from pathlib import Path

logging.basicConfig(
    filename="logs/ingestion.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

source = Path("data/raw/theophylline.csv")

try:
    logging.info("Data ingestion started")

    fingerprint = hashlib.sha256(source.read_bytes()).hexdigest()

    df = pd.read_csv(source)

    required = ["rownames", "Subject", "Wt", "Dose", "Time", "conc"]

    if list(df.columns) != required:
        raise ValueError("Unexpected dataset structure")

    if df.empty:
        raise ValueError("Empty dataset")

    logging.info(f"Source: {source}")
    logging.info(f"SHA256: {fingerprint}")
    logging.info(f"Records: {len(df)}")
    logging.info(f"Subjects: {df['Subject'].nunique()}")

    df.to_csv("data/processed/ingested_data.csv", index=False)

    logging.info("Data ingestion completed successfully")

    print("INGESTION SUCCESSFUL")
    print("Records:", len(df))
    print("Columns:", len(df.columns))
    print("Subjects:", df["Subject"].nunique())
    print("Schema validation: PASSED")
    print("Source fingerprint:", fingerprint)

except Exception:
    logging.exception("Data ingestion failed")
    raise

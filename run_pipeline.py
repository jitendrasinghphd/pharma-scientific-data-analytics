import subprocess
import sys
import logging
from pathlib import Path
from datetime import datetime

root = Path(__file__).resolve().parent

for folder in ["logs", "reports", "data/processed", "data/curated"]:
    (root / folder).mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=root / "logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

steps = [
    "src/ingestion.py",
    "src/integrity_check.py",
    "src/validation.py",
    "src/review_queue.py",
    "src/classify_events.py",
    "src/normalize_data.py",
    "src/create_database.py",
    "src/subject_summary.py"
]

start = datetime.now()

print("PHARMACEUTICAL ETL PIPELINE STARTED")
logging.info("Pipeline started")

try:
    for step in steps:
        print(f"\nRunning: {step}", flush=True)
        logging.info(f"Running: {step}")

        subprocess.run(
            [sys.executable, step],
            cwd=root,
            check=True
        )

        logging.info(f"Completed: {step}")

    subprocess.run(
        [sys.executable, "-m", "pytest",
         "tests/test_clinical_data.py", "-q"],
        cwd=root,
        check=True
    )

    elapsed = datetime.now() - start

    print("\nPIPELINE COMPLETED SUCCESSFULLY")
    print("Scripts executed:", len(steps))
    print("Execution time:", elapsed)

    logging.info(f"Pipeline successful: {elapsed}")

except subprocess.CalledProcessError as error:
    logging.exception("Pipeline failed")
    print("PIPELINE FAILED:", error)
    raise

import pandas as pd
import sqlite3
import logging
from pathlib import Path

logging.basicConfig(
    filename="logs/validation.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logging.info("SQL validation started")

df = pd.read_csv("data/processed/ingested_data.csv")

conn = sqlite3.connect("data/processed/pharma.db")

df.to_sql("raw", conn, if_exists="replace", index=False)

query = Path("audit.sql").read_text(encoding="utf-8-sig")

result = pd.read_sql_query(query, conn)

result.to_sql("validated", conn, if_exists="replace", index=False)

result.to_csv("reports/validation_report.csv", index=False)

flagged = result[result["review"] == 1]

flagged.to_csv("reports/flagged_records.csv", index=False)

print("PHARMACEUTICAL DATA VALIDATION")
print("Total records:", len(result))
print("Flagged records:", len(flagged))
print("Unflagged records:", len(result)-len(flagged))
print("Quality pass rate (%):", round((1-len(flagged)/len(result))*100,2))

logging.info(f"Total records: {len(result)}")
logging.info(f"Flagged records: {len(flagged)}")
logging.info("SQL validation completed")

conn.close()

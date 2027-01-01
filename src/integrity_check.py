import hashlib
from pathlib import Path

source = Path("data/raw/theophylline.csv")
log = Path("logs/ingestion.log")

current_hash = hashlib.sha256(source.read_bytes()).hexdigest()

previous_hash = None
candidate = None

for line in log.read_text().splitlines():
    if "Data ingestion started" in line:
        candidate = None
    if "SHA256:" in line:
        candidate = line.split("SHA256:")[-1].strip()
    if "completed successfully" in line and candidate:
        previous_hash = candidate
        break

if previous_hash is None:
    raise ValueError("No successful ingestion reference found")

print("DATA INTEGRITY REPORT")
print("Original fingerprint:", previous_hash)
print("Current fingerprint:", current_hash)

if current_hash == previous_hash:
    print("Integrity check: PASSED")
    print("Source file unchanged")
else:
    print("Integrity check: FAILED")
    print("Source file modified - review required")
    raise SystemExit(1)

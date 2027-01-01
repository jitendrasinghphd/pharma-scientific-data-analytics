from pathlib import Path
from hashlib import sha256
from time import sleep

from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceExistsError

print("=== PHARMACEUTICAL AZURE STORAGE ===")

root = Path(__file__).resolve().parents[2]

service = BlobServiceClient.from_connection_string(
    "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;",
    api_version="2023-11-03"
)

# Confirm emulator availability

for attempt in range(10):
    try:
        service.get_account_information()
        break
    except Exception:
        if attempt == 9:
            raise
        sleep(2)

print("Azurite connection | PASS")

# Map local directories to storage containers

storage_map = {
    "pharma-raw": root / "data" / "raw",
    "pharma-processed": root / "docker_output" / "processed",
    "pharma-curated": root / "docker_output" / "curated",
    "pharma-reports": root / "docker_output" / "reports"
}

expected_counts = {
    "pharma-raw": 2,
    "pharma-processed": 3,
    "pharma-curated": 4,
    "pharma-reports": 4
}

verified = 0
total_bytes = 0

for container_name, folder in storage_map.items():

    print(f"\nCONTAINER: {container_name}")

    if not folder.is_dir():
        raise FileNotFoundError(folder)

    container = service.get_container_client(container_name)

    try:
        container.create_container()
        print("Container created")

    except ResourceExistsError:
        print("Container already exists")

    files = sorted(
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in {".csv", ".db"}
    )

    if len(files) != expected_counts[container_name]:
        raise ValueError(
            f"{container_name}: expected "
            f"{expected_counts[container_name]} files, "
            f"found {len(files)}"
        )

    for file in files:

        original = file.read_bytes()

        if not original:
            raise ValueError(f"Empty file: {file.name}")

        original_hash = sha256(original).hexdigest()

        blob = container.get_blob_client(file.name)

        # Preserve existing files if contents differ
        if not blob.exists():

            blob.upload_blob(
                original,
                overwrite=False,
                metadata={
                    "sha256": original_hash,
                    "project": "pharmaceutical_etl"
                }
            )

        # Download and compare actual content
        downloaded = blob.download_blob().readall()

        downloaded_hash = sha256(downloaded).hexdigest()

        if original_hash != downloaded_hash:
            raise ValueError(
                f"Integrity mismatch: {file.name}"
            )

        print(
            f"{file.name} | "
            f"{len(original)} bytes | SHA256 PASS"
        )

        verified += 1
        total_bytes += len(original)

print("\n=== STORAGE VERIFICATION SUMMARY ===")

print("Containers verified:", len(storage_map))
print("Files verified:", verified)
print("Total bytes verified:", total_bytes)

if verified != 13:
    raise ValueError("Unexpected file count")

print("Integrity failures: 0")
print("=== AZURE STORAGE EMULATION SUCCESSFUL ===")


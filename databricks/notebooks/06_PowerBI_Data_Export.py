# Databricks notebook source
import pandas as pd
import zipfile
import io
import os

print("=== POWER BI AUTOMATED EXPORT ===")

# Create dedicated reporting storage

spark.sql("""
    CREATE VOLUME IF NOT EXISTS
    workspace.pharma_gold.powerbi_exports
""")

export_path = "/Volumes/workspace/pharma_gold/powerbi_exports"

zip_path = f"{export_path}/pharma_powerbi_data.zip"

# Define reporting datasets

tables = {
    "study_quality_metrics": 2,
    "theophylline_pk_summary": 12,
    "phenobarbital_pk_summary": 59,
    "clinical_event_distribution": 2,
    "scientific_review_summary": 1
}

datasets = {}

print("\n1. GOLD TABLE VERIFICATION")

for table, expected in tables.items():

    df = spark.table(
        f"workspace.pharma_gold.{table}"
    ).drop("_generated_at").toPandas()

    if len(df) != expected:
        raise ValueError(
            f"{table}: Unexpected record count"
        )

    # Add drug names

    df["Drug_Name"] = df["Study_ID"].map({
        "THEO-PK-001": "Theophylline",
        "PHENO-PK-001": "Phenobarbital"
    })

    if df["Drug_Name"].isna().any():
        raise ValueError("Unrecognized study identifier")

    # Create unique subject identifiers

    if "Subject" in df.columns:

        df["Subject_Key"] = (
            df["Study_ID"].astype(str)
            + "-"
            + df["Subject"].astype(str)
        )

        if df["Subject_Key"].duplicated().any():
            raise ValueError("Duplicate subject identifier")

        df = df.sort_values("Subject")

    datasets[table] = df

    print(f"{table} | {len(df)} rows | PASS")


# Verify dashboard KPIs

print("\n2. DASHBOARD KPI VERIFICATION")

quality = datasets["study_quality_metrics"]

checks = {
    "Total studies": (
        quality["Study_ID"].nunique(), 2
    ),
    "Total records": (
        quality["Total_Records"].sum(), 876
    ),
    "Study-subject count": (
        quality["Unique_Subjects"].sum(), 71
    ),
    "Scientific review records": (
        quality["Review_Records"].sum(), 3
    )
}

for name, (actual, expected) in checks.items():

    if actual != expected:
        raise ValueError(
            f"{name}: Expected {expected}, found {actual}"
        )

    print(f"{name}: {actual} | PASS")


# Generate ZIP archive in memory

print("\n3. GENERATING CSV EXPORTS")

buffer = io.BytesIO()

with zipfile.ZipFile(
    buffer,
    mode="w",
    compression=zipfile.ZIP_DEFLATED
) as archive:

    for name, df in datasets.items():

        csv_content = df.to_csv(
            index=False
        ).encode("utf-8-sig")

        archive.writestr(
            f"{name}.csv",
            csv_content
        )

        print(f"{name}.csv | EXPORTED")


# Save ZIP to Unity Catalog volume

with open(zip_path, "wb") as output:
    output.write(buffer.getvalue())


# Verify saved ZIP file

print("\n4. EXPORT INTEGRITY VERIFICATION")

with open(zip_path, "rb") as source:

    saved_zip = io.BytesIO(source.read())

    with zipfile.ZipFile(saved_zip, "r") as archive:

        if archive.testzip() is not None:
            raise ValueError("ZIP integrity failure")

        if len(archive.namelist()) != 5:
            raise ValueError("Unexpected file count")

        for name, expected in tables.items():

            with archive.open(f"{name}.csv") as file:

                verified = pd.read_csv(file)

                if len(verified) != expected:
                    raise ValueError(
                        f"{name}: Export verification failed"
                    )

                print(f"{name} | VERIFIED")


print("\n=== EXPORT SUMMARY ===")
print("CSV files: 5")
print("ZIP integrity: PASS")
print("Storage location:", zip_path)
print("File size:", os.path.getsize(zip_path), "bytes")

print("\n=== POWER BI EXPORT SUCCESSFUL ===")
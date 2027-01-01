# Databricks notebook source
from pyspark.sql import functions as F
from uuid import uuid4

print("=== DELTA LAKE VERSIONING AND AUDIT ===")

# 1. Inventory of existing Delta tables

tables = {
    "pharma_bronze.theophylline_raw": 132,
    "pharma_bronze.phenobarbital_raw": 744,
    "pharma_silver.theophylline_validated": 132,
    "pharma_silver.phenobarbital_events": 744,
    "pharma_gold.theophylline_pk_summary": 12,
    "pharma_gold.phenobarbital_pk_summary": 59,
    "pharma_gold.study_quality_metrics": 2,
    "pharma_gold.clinical_event_distribution": 2,
    "pharma_gold.scientific_review_summary": 1
}

print("\n1. DELTA TABLE INVENTORY")

audit_records = []

for name, expected in tables.items():

    table = f"workspace.{name}"

    count = spark.table(table).count()

    if count != expected:
        raise ValueError(
            f"{name}: expected {expected}, found {count}"
        )

    history = spark.sql(
        f"DESCRIBE HISTORY {table} LIMIT 1"
    ).first()

    audit_records.append((
        name,
        count,
        history["version"],
        str(history["timestamp"]),
        history["operation"]
    ))

    print(
        f"{name} | {count} rows | "
        f"Version {history['version']} | PASS"
    )

audit_df = spark.createDataFrame(
    audit_records,
    [
        "Table_Name",
        "Record_Count",
        "Current_Version",
        "Last_Modified",
        "Last_Operation"
    ]
)

display(audit_df.orderBy("Table_Name"))


# 2. Inspect Gold table transaction history

print("\n2. TRANSACTION HISTORY")

display(
    spark.sql("""
        DESCRIBE HISTORY
        workspace.pharma_gold.study_quality_metrics
    """).select(
        "version",
        "timestamp",
        "operation",
        "operationMetrics"
    )
)


# 3. Create isolated audit demonstration schema

print("\n3. AUDIT DEMONSTRATION SETUP")

spark.sql("""
    CREATE SCHEMA IF NOT EXISTS workspace.pharma_audit
""")

demo_table = (
    "workspace.pharma_audit.review_demo_"
    + uuid4().hex[:8]
)

print("Demonstration table:", demo_table)


# 4. Create initial version

spark.sql(f"""
    CREATE TABLE {demo_table}
    USING DELTA
    AS
    SELECT
        Study_ID,
        Subject,
        Time,
        conc,
        QC_Issue,
        'OPEN' AS Review_Status,
        TRUE AS Is_Simulation
    FROM workspace.pharma_silver.theophylline_validated
    WHERE QC_Status = 'REVIEW'
""")

initial_version = spark.sql(
    f"DESCRIBE HISTORY {demo_table} LIMIT 1"
).first()["version"]

initial_df = spark.sql(f"""
    SELECT *
    FROM {demo_table}
    VERSION AS OF {initial_version}
""")

if initial_df.count() != 3:
    raise ValueError("Initial review count mismatch")

print(f"Initial version: {initial_version}")
print("Original review records: 3")

display(initial_df.orderBy("Subject"))


# 5. Simulate a change in review workflow

print("\n4. SIMULATED REVIEW STATUS UPDATE")

spark.sql(f"""
    UPDATE {demo_table}
    SET Review_Status = 'UNDER_REVIEW'
    WHERE Subject = 1
""")

latest_version = spark.sql(
    f"DESCRIBE HISTORY {demo_table} LIMIT 1"
).first()["version"]

if latest_version <= initial_version:
    raise ValueError("New Delta version not created")

print(f"Updated version: {latest_version}")


# 6. Retrieve historical and current snapshots

print("\n5. DELTA TIME TRAVEL")

historical = spark.sql(f"""
    SELECT *
    FROM {demo_table}
    VERSION AS OF {initial_version}
""")

current = spark.sql(f"""
    SELECT *
    FROM {demo_table}
    VERSION AS OF {latest_version}
""")

print("Historical snapshot")
display(historical.orderBy("Subject"))

print("Current snapshot")
display(current.orderBy("Subject"))


# 7. Compare review status changes

print("\n6. CHANGE DETECTION")

comparison = (
    historical.alias("old")
    .join(
        current.alias("new"),
        ["Study_ID", "Subject"],
        "inner"
    )
    .select(
        "Study_ID",
        "Subject",
        F.col("old.Review_Status").alias("Previous_Status"),
        F.col("new.Review_Status").alias("Current_Status"),
        (
            F.col("old.Review_Status") !=
            F.col("new.Review_Status")
        ).alias("Status_Changed")
    )
)

display(comparison.orderBy("Subject"))


# 8. Verify original scientific measurements

print("\n7. SCIENTIFIC DATA INTEGRITY")

scientific_columns = [
    "Study_ID",
    "Subject",
    "Time",
    "conc",
    "QC_Issue"
]

before = historical.select(*scientific_columns)
after = current.select(*scientific_columns)

differences = (
    before.exceptAll(after).count()
    + after.exceptAll(before).count()
)

if differences != 0:
    raise ValueError("Scientific measurements changed")

print("Scientific measurement differences: 0 | PASS")


# 9. Automated reproducibility checks

print("\n8. AUTOMATED VERSIONING CHECKS")

checks = {
    "Original Delta tables verified": (
        len(audit_records), 9
    ),

    "Historical records": (
        historical.count(), 3
    ),

    "Current records": (
        current.count(), 3
    ),

    "Original open queries": (
        historical.filter(
            "Review_Status = 'OPEN'"
        ).count(), 3
    ),

    "Current open queries": (
        current.filter(
            "Review_Status = 'OPEN'"
        ).count(), 2
    ),

    "Simulated under-review queries": (
        current.filter(
            "Review_Status = 'UNDER_REVIEW'"
        ).count(), 1
    ),

    "Changed review statuses": (
        comparison.filter("Status_Changed").count(), 1
    ),

    "Scientific measurement changes": (
        differences, 0
    )
}

for name, (actual, expected) in checks.items():

    if actual != expected:
        raise ValueError(
            f"{name}: expected {expected}, found {actual}"
        )

    print(f"{name}: {actual} | PASS")


# 10. Display complete demonstration history

print("\n9. FINAL TRANSACTION HISTORY")

display(
    spark.sql(
        f"DESCRIBE HISTORY {demo_table}"
    ).select(
        "version",
        "timestamp",
        "operation",
        "operationMetrics"
    )
)

print("\n=== DELTA LAKE VERSIONING SUCCESSFUL ===")
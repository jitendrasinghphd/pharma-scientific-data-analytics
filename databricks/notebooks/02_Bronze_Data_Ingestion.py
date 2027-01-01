# Databricks notebook source
from pyspark.sql import functions as F

print("=== BRONZE DELTA TABLE CREATION ===")

raw_path = "/Volumes/workspace/pharma_bronze/raw_files"

datasets = {
    "theophylline": 132,
    "phenobarbital": 744
}

for dataset, expected_count in datasets.items():

    df = (
        spark.read
        .option("header", "true")
        .option("inferSchema", "false")
        .option("mode", "FAILFAST")
        .csv(f"{raw_path}/{dataset}.csv")
    )

    if df.count() != expected_count:
        raise ValueError(f"Source count mismatch: {dataset}")

    bronze_df = (
        df
        .withColumn("_source_file", F.lit(f"{dataset}.csv"))
        .withColumn("_ingestion_timestamp", F.current_timestamp())
        .withColumn("_source_layer", F.lit("BRONZE"))
    )

    view_name = f"{dataset}_staging"
    table_name = f"workspace.pharma_bronze.{dataset}_raw"

    bronze_df.createOrReplaceTempView(view_name)

    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {table_name}
        USING DELTA
        AS SELECT * FROM {view_name}
    """)

    saved_df = spark.table(table_name)

    actual_count = saved_df.count()

    if actual_count != expected_count:
        raise ValueError(f"Table count mismatch: {dataset}")

    print(f"\n{dataset.upper()}")
    print(f"Records: {actual_count}")
    print(f"Columns: {len(saved_df.columns)}")
    print("Verification: PASS")

    display(saved_df.limit(5))

print("\n=== BRONZE TABLE INVENTORY ===")

display(
    spark.sql("SHOW TABLES IN workspace.pharma_bronze")
)

print("\n=== BRONZE INGESTION COMPLETED SUCCESSFULLY ===")

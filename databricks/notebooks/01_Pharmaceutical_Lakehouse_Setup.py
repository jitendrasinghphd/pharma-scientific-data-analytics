# Databricks notebook source
print("=== PHARMACEUTICAL LAKEHOUSE SETUP ===")

# Identify the current catalog
catalog = spark.sql(
    "SELECT current_catalog()"
).first()[0]

print(f"Current catalog: {catalog}")

# Create pharmaceutical data schemas
schemas = [
    "pharma_bronze",
    "pharma_silver",
    "pharma_gold"
]

for schema in schemas:
    spark.sql(
        f"CREATE SCHEMA IF NOT EXISTS `{catalog}`.`{schema}`"
    )
    print(f"{schema} | READY")

# Create managed storage for source datasets
spark.sql(f"""
    CREATE VOLUME IF NOT EXISTS
    `{catalog}`.pharma_bronze.raw_files
""")

print("Raw data volume | READY")

# Define storage location
raw_path = f"/Volumes/{catalog}/pharma_bronze/raw_files"

print(f"Storage path: {raw_path}")

# Verify schemas
print("\n=== SCHEMA VERIFICATION ===")

display(
    spark.sql(f"SHOW SCHEMAS IN `{catalog}`")
    .filter("databaseName LIKE 'pharma_%'")
)

# Verify storage volume
print("\n=== VOLUME VERIFICATION ===")

display(
    spark.sql(
        f"SHOW VOLUMES IN `{catalog}`.pharma_bronze"
    )
)

print("\n=== LAKEHOUSE SETUP COMPLETE ===")
# Databricks notebook source
from pyspark.sql import functions as F
from pyspark.sql.window import Window

print("=== PHARMACEUTICAL SILVER DATA PROCESSING ===")

# 1. Load Bronze tables

theo = spark.table(
    "workspace.pharma_bronze.theophylline_raw"
)

pheno = spark.table(
    "workspace.pharma_bronze.phenobarbital_raw"
)

print("\n1. BRONZE DATA LOADED")
print("Theophylline:", theo.count())
print("Phenobarbital:", pheno.count())


# 2. Standardize numeric data types

def standardize(df, mappings):
    for column, dtype in mappings.items():

        raw = F.trim(F.col(column))

        cleaned = F.when(
            F.upper(raw).isin("", "NA", "N/A", "NULL"),
            F.lit(None)
        ).otherwise(raw)

        df = df.withColumn(column, cleaned)

        invalid = df.filter(
            F.col(column).isNotNull() &
            F.expr(f"try_cast(`{column}` AS {dtype})").isNull()
        ).count()

        if invalid > 0:
            raise ValueError(
                f"{column}: {invalid} invalid numeric values"
            )

        df = df.withColumn(
            column,
            F.col(column).cast(dtype)
        )

    return df


theo = standardize(theo, {
    "rownames": "int",
    "Subject": "int",
    "Wt": "double",
    "Dose": "double",
    "Time": "double",
    "conc": "double"
})

pheno = standardize(pheno, {
    "rownames": "int",
    "Subject": "int",
    "Wt": "double",
    "Apgar": "int",
    "time": "double",
    "dose": "double",
    "conc": "double"
})

print("\n2. DATA TYPE STANDARDIZATION COMPLETE")

theo.printSchema()
pheno.printSchema()


# 3. Missing-value assessment

def missing_report(df, name):

    print(f"\n{name} - MISSING VALUES")

    display(
        df.select([
            F.sum(
                F.when(F.col(c).isNull(), 1)
                .otherwise(0)
            ).alias(c)
            for c in df.columns
        ])
    )


print("\n3. MISSING VALUE ASSESSMENT")

missing_report(theo, "THEOPHYLLINE")
missing_report(pheno, "PHENOBARBITAL")


# 4. Duplicate detection

def flag_duplicates(df, columns):

    window = Window.partitionBy(*columns)

    return df.withColumn(
        "Potential_Duplicate",
        F.count("*").over(window) > 1
    )


theo = flag_duplicates(
    theo,
    ["Subject", "Time", "Dose", "conc"]
)

pheno = flag_duplicates(
    pheno,
    ["Subject", "time", "dose", "conc"]
)

print("\n4. POTENTIAL DUPLICATE CHECK")

print(
    "Theophylline:",
    theo.filter(F.col("Potential_Duplicate")).count()
)

print(
    "Phenobarbital:",
    pheno.filter(F.col("Potential_Duplicate")).count()
)


# 5. Theophylline scientific validation

theo_silver = (
    theo
    .withColumn("Study_ID", F.lit("THEO-PK-001"))
    .withColumn(
        "QC_Issue",
        F.when(
            F.col("Subject").isNull() |
            F.col("Time").isNull() |
            F.col("conc").isNull(),
            "Missing required measurement"
        )
        .when(
            F.col("conc") < 0,
            "Negative concentration"
        )
        .when(
            F.col("Time") < 0,
            "Negative sampling time"
        )
        .when(
            (F.col("Time") == 0) &
            (F.col("conc") > 0),
            "Positive baseline concentration"
        )
        .otherwise("NONE")
    )
    .withColumn(
        "QC_Status",
        F.when(
            F.col("QC_Issue") != "NONE",
            "REVIEW"
        ).otherwise("PASS")
    )
    .withColumn("_source_layer", F.lit("SILVER"))
    .withColumn("_processed_at", F.current_timestamp())
)

print("\n5. THEOPHYLLINE SCIENTIFIC VALIDATION")

display(
    theo_silver.groupBy(
        "QC_Status", "QC_Issue"
    ).count()
)

display(
    theo_silver.filter(
        F.col("QC_Status") == "REVIEW"
    ).select(
        "Study_ID", "Subject", "Time",
        "conc", "QC_Issue"
    ).orderBy("Subject")
)


# 6. Phenobarbital event classification

pheno_silver = (
    pheno
    .withColumn("Study_ID", F.lit("PHENO-PK-001"))
    .withColumn(
        "Event_Type",
        F.when(
            F.col("dose").isNotNull() &
            F.col("conc").isNull(),
            "DOSING"
        )
        .when(
            F.col("dose").isNull() &
            F.col("conc").isNotNull(),
            "CONCENTRATION"
        )
        .otherwise("AMBIGUOUS")
    )
    .withColumn(
        "QC_Status",
        F.when(
            (F.col("Event_Type") == "AMBIGUOUS") |
            F.col("Subject").isNull() |
            F.col("time").isNull() |
            (F.col("time") < 0) |
            (F.col("dose") < 0) |
            (F.col("conc") < 0),
            "REVIEW"
        ).otherwise("PASS")
    )
    .withColumn("_source_layer", F.lit("SILVER"))
    .withColumn("_processed_at", F.current_timestamp())
)

print("\n6. PHENOBARBITAL EVENT CLASSIFICATION")

display(
    pheno_silver.groupBy(
        "Event_Type", "QC_Status"
    ).count()
)


# 7. Automated scientific verification

print("\n7. AUTOMATED QUALITY CHECKS")

checks = {
    "Theophylline records": (
        theo_silver.count(), 132
    ),
    "Theophylline review records": (
        theo_silver.filter("QC_Status = 'REVIEW'").count(), 3
    ),
    "Phenobarbital records": (
        pheno_silver.count(), 744
    ),
    "Unique phenobarbital subjects": (
        pheno_silver.select("Subject").distinct().count(), 59
    ),
    "Dosing events": (
        pheno_silver.filter("Event_Type = 'DOSING'").count(), 589
    ),
    "Concentration events": (
        pheno_silver.filter(
            "Event_Type = 'CONCENTRATION'"
        ).count(), 155
    ),
    "Ambiguous events": (
        pheno_silver.filter(
            "Event_Type = 'AMBIGUOUS'"
        ).count(), 0
    )
}

for name, (actual, expected) in checks.items():

    if actual != expected:
        raise ValueError(
            f"{name}: expected {expected}, found {actual}"
        )

    print(f"{name}: {actual} | PASS")


# 8. Save validated Silver Delta tables

print("\n8. SILVER DELTA TABLE CREATION")

silver_tables = {
    "theophylline_validated": theo_silver,
    "phenobarbital_events": pheno_silver
}

for name, df in silver_tables.items():

    view = f"{name}_staging"
    table = f"workspace.pharma_silver.{name}"

    df.createOrReplaceTempView(view)

    spark.sql(f"""
        CREATE OR REPLACE TABLE {table}
        USING DELTA
        AS SELECT * FROM {view}
    """)

    saved_count = spark.table(table).count()

    if saved_count != df.count():
        raise ValueError(f"Storage verification failed: {name}")

    print(f"{name} | {saved_count} records | SAVED")


# 9. Final inventory

display(
    spark.sql("SHOW TABLES IN workspace.pharma_silver")
    .filter("isTemporary = false")
)

print("\n=== SILVER PROCESSING COMPLETED SUCCESSFULLY ===")
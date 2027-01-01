# Databricks notebook source
from pyspark.sql import functions as F
from pyspark.sql.window import Window

print("=== GOLD PHARMACOKINETIC ANALYTICS ===")

# 1. Load Silver tables

theo = spark.table(
    "workspace.pharma_silver.theophylline_validated"
)

pheno = spark.table(
    "workspace.pharma_silver.phenobarbital_events"
)

print("\n1. SILVER TABLES LOADED")

print("Theophylline:", theo.count())
print("Phenobarbital:", pheno.count())


# 2. Scientific quality overview

print("\n2. STUDY QUALITY METRICS")

def quality_summary(df):

    return (
        df.groupBy("Study_ID")
        .agg(
            F.count("*").alias("Total_Records"),

            F.countDistinct("Subject")
            .alias("Unique_Subjects"),

            F.sum(
                F.when(F.col("QC_Status") == "PASS", 1)
                .otherwise(0)
            ).alias("Passed_Records"),

            F.sum(
                F.when(F.col("QC_Status") == "REVIEW", 1)
                .otherwise(0)
            ).alias("Review_Records"),

            F.sum(
                F.when(F.col("Potential_Duplicate"), 1)
                .otherwise(0)
            ).alias("Potential_Duplicates")
        )
        .withColumn(
            "Quality_Pass_Rate",
            F.round(
                F.col("Passed_Records") /
                F.col("Total_Records") * 100,
                2
            )
        )
    )


quality_metrics = (
    quality_summary(theo)
    .unionByName(quality_summary(pheno))
)

display(quality_metrics)


# 3. Theophylline subject-level PK analytics

print("\n3. THEOPHYLLINE PK ANALYTICS")

theo_valid = theo.filter(
    (F.col("QC_Status") == "PASS") &
    (~F.col("Potential_Duplicate"))
)

theo_summary = (
    theo_valid
    .groupBy("Study_ID", "Subject")
    .agg(
        F.min("Wt").alias("Weight"),
        F.min("Dose").alias("Recorded_Dose"),

        F.count("conc").alias("Sample_Count"),

        F.round(F.avg("conc"), 3)
        .alias("Mean_Concentration"),

        F.max("conc").alias("Observed_Cmax"),

        F.min("Time").alias("First_Sample_Time"),

        F.max("Time").alias("Last_Sample_Time")
    )
)

# Identify earliest observed maximum concentration

theo_window = (
    Window.partitionBy("Study_ID", "Subject")
    .orderBy(
        F.col("conc").desc(),
        F.col("Time").asc(),
        F.col("rownames").asc()
    )
)

theo_peak = (
    theo_valid
    .withColumn(
        "Peak_Rank",
        F.row_number().over(theo_window)
    )
    .filter(F.col("Peak_Rank") == 1)
    .select(
        "Study_ID",
        "Subject",
        F.col("Time").alias("Observed_Tmax")
    )
)

theo_gold = (
    theo_summary
    .join(
        theo_peak,
        ["Study_ID", "Subject"],
        "left"
    )
)

display(theo_gold.orderBy("Subject"))


# 4. Phenobarbital subject-level analytics

print("\n4. PHENOBARBITAL PK ANALYTICS")

pheno_valid = pheno.filter(
    (F.col("QC_Status") == "PASS") &
    (~F.col("Potential_Duplicate"))
)

pheno_summary = (
    pheno_valid
    .groupBy("Study_ID", "Subject")
    .agg(
        F.min("Wt").alias("Weight"),

        F.min("Apgar").alias("Apgar_Score"),

        F.sum(
            F.when(
                F.col("Event_Type") == "DOSING", 1
            ).otherwise(0)
        ).alias("Dose_Count"),

        F.sum(
            F.when(
                F.col("Event_Type") == "CONCENTRATION", 1
            ).otherwise(0)
        ).alias("Sample_Count"),

        F.round(F.sum("dose"), 3)
        .alias("Total_Administered_Dose"),

        F.round(F.avg("conc"), 3)
        .alias("Mean_Concentration"),

        F.max("conc").alias("Observed_Cmax")
    )
)

pheno_window = (
    Window.partitionBy("Study_ID", "Subject")
    .orderBy(
        F.col("conc").desc(),
        F.col("time").asc(),
        F.col("rownames").asc()
    )
)

pheno_peak = (
    pheno_valid
    .filter(F.col("Event_Type") == "CONCENTRATION")
    .withColumn(
        "Peak_Rank",
        F.row_number().over(pheno_window)
    )
    .filter(F.col("Peak_Rank") == 1)
    .select(
        "Study_ID",
        "Subject",
        F.col("time").alias("Peak_Observation_Time")
    )
)

pheno_gold = (
    pheno_summary
    .join(
        pheno_peak,
        ["Study_ID", "Subject"],
        "left"
    )
)

display(pheno_gold.orderBy("Subject"))


# 5. Dashboard-ready clinical event distribution

print("\n5. CLINICAL EVENT DISTRIBUTION")

event_summary = (
    pheno
    .groupBy("Study_ID", "Event_Type")
    .agg(
        F.count("*").alias("Event_Count"),
        F.countDistinct("Subject")
        .alias("Subjects_With_Event")
    )
)

event_window = Window.partitionBy("Study_ID")

event_summary = (
    event_summary
    .withColumn(
        "Event_Percentage",
        F.round(
            F.col("Event_Count") /
            F.sum("Event_Count").over(event_window)
            * 100,
            2
        )
    )
)

display(event_summary)


# 6. Scientific review summary

print("\n6. SCIENTIFIC REVIEW SUMMARY")

review_summary = (
    theo
    .filter(F.col("QC_Status") == "REVIEW")
    .groupBy("Study_ID", "QC_Issue")
    .agg(
        F.count("*").alias("Flagged_Records"),
        F.countDistinct("Subject")
        .alias("Affected_Subjects")
    )
)

display(review_summary)


# 7. Verify subject attributes are consistent

print("\n7. SUBJECT ATTRIBUTE VERIFICATION")

for df, fields in [
    (theo, ["Wt", "Dose"]),
    (pheno, ["Wt", "Apgar"])
]:

    for field in fields:

        conflicts = (
            df.groupBy("Study_ID", "Subject")
            .agg(
                F.countDistinct(field).alias("values")
            )
            .filter(F.col("values") > 1)
            .count()
        )

        if conflicts > 0:
            raise ValueError(
                f"Inconsistent subject attribute: {field}"
            )

        print(f"{field} | PASS")


# 8. Automated analytical verification

print("\n8. AUTOMATED GOLD QUALITY CHECKS")

checks = {
    "Theophylline subjects": (
        theo_gold.count(), 12
    ),

    "Phenobarbital subjects": (
        pheno_gold.count(), 59
    ),

    "Theophylline accepted observations": (
        theo_gold.agg(
            F.sum("Sample_Count")
        ).first()[0], 129
    ),

    "Phenobarbital dosing events": (
        pheno_gold.agg(
            F.sum("Dose_Count")
        ).first()[0], 589
    ),

    "Phenobarbital PK measurements": (
        pheno_gold.agg(
            F.sum("Sample_Count")
        ).first()[0], 155
    ),

    "Study quality summaries": (
        quality_metrics.count(), 2
    ),

    "Clinical event categories": (
        event_summary.count(), 2
    ),

    "Flagged scientific records": (
        review_summary.agg(
            F.sum("Flagged_Records")
        ).first()[0], 3
    )
}

for name, (actual, expected) in checks.items():

    if actual != expected:
        raise ValueError(
            f"{name}: expected {expected}, found {actual}"
        )

    print(f"{name}: {actual} | PASS")


# 9. Create five Gold Delta tables

print("\n9. GOLD DELTA TABLE CREATION")

gold_tables = {
    "theophylline_pk_summary": theo_gold,
    "phenobarbital_pk_summary": pheno_gold,
    "study_quality_metrics": quality_metrics,
    "clinical_event_distribution": event_summary,
    "scientific_review_summary": review_summary
}

for name, df in gold_tables.items():

    output_df = df.withColumn(
        "_generated_at",
        F.current_timestamp()
    )

    view = f"{name}_staging"
    table = f"workspace.pharma_gold.{name}"

    output_df.createOrReplaceTempView(view)

    spark.sql(f"""
        CREATE OR REPLACE TABLE {table}
        USING DELTA
        AS SELECT * FROM {view}
    """)

    saved_count = spark.table(table).count()

    if saved_count != df.count():
        raise ValueError(f"Storage verification failed: {name}")

    print(f"{name} | {saved_count} rows | SAVED")


# 10. Verify Gold inventory

print("\n10. GOLD TABLE INVENTORY")

display(
    spark.sql("SHOW TABLES IN workspace.pharma_gold")
    .filter("isTemporary = false")
)

print("\n=== GOLD ANALYTICS COMPLETED SUCCESSFULLY ===")
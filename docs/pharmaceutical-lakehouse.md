# Pharmaceutical Lakehouse and Clinical Analytics

## Project Overview

An independent pharmaceutical data engineering project integrating Python, SQL, Docker, Databricks, Delta Lake, Azure Storage emulation and Power BI.

## Technology Stack

| Technology | Application |
|---|---|
| Python and pandas | Data ingestion and transformation |
| SQL and SQLite | Relational data modeling |
| Docker | Reproducible execution |
| Databricks and PySpark | Distributed data processing |
| Delta Lake | Versioning and transaction history |
| Unity Catalog | Data organization |
| Azure SDK and Azurite | Local blob storage verification |
| Power BI | Interactive clinical analytics |
| GitHub Actions | Automated ETL testing |

## Medallion Architecture

- Bronze - Raw pharmacokinetic data ingestion
- Silver - Validation, normalization and scientific review
- Gold - Subject-level pharmacokinetic summaries and quality metrics

## Scientific Validation Results

| Metric | Result |
|---|---:|
| Studies | 2 |
| Study subjects | 71 |
| Source records | 876 |
| Passed records | 873 |
| Scientific review records | 3 |
| Overall quality pass rate | 99.66% |
| Phenobarbital dosing events | 589 |
| Phenobarbital PK measurements | 155 |
| Accepted Theophylline observations | 129 |

## Scientific Data Integrity

Three positive baseline Theophylline concentrations were flagged for scientific review. Original measurements were preserved.

Delta Lake version history was used to demonstrate review-status changes without altering scientific measurements.

## Databricks Notebooks

Execute the six notebooks sequentially from the databricks/notebooks directory.

1. Pharmaceutical Lakehouse Setup
2. Bronze Data Ingestion
3. Silver Data Validation
4. Gold Pharmacokinetic Analytics
5. Delta Lake Versioning Audit
6. Power BI Data Export

## Dashboard Previews

The following browser previews illustrate the companion clinical analytics dashboards.

### Clinical Data Quality
![Clinical quality](dashboard/Clinical_Data_Quality.png)

### Phenobarbital Analytics
![Phenobarbital](dashboard/Phenobarbital_Analytics.png)

### Theophylline Analytics
![Theophylline](dashboard/Theophylline_Analytics.png)

## Implementation Scope

- Azure Blob Storage was emulated locally using Azurite.
- Power BI uses embedded study data snapshots.
- Databricks reporting exports are generated separately.
- GitHub Actions validates the local ETL workflow.
- Public pharmacokinetic datasets are used for educational purposes.
- This is an independent demonstration project.

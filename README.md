# Pharmaceutical Data Engineering & Clinical Analytics

Two pharmacokinetic studies, 71 study subjects and 876 source records. **873 records passed validation (99.66%)**. Three theophylline measurements had positive concentrations at time zero. I kept the original values and flagged them for scientific review.

[Download the Power BI report](powerbi/Pharmaceutical_Analytics_Dashboard.pbix?raw=true) · [View all three dashboard previews](docs/pharmaceutical-lakehouse.md#dashboard-previews) · [Browse the six Databricks notebooks](databricks/notebooks)

[![Clinical data quality preview showing study counts, validation rates and three baseline flags](docs/dashboard/Clinical_Data_Quality.png)](docs/pharmaceutical-lakehouse.md)

The Power BI report opens with study quality and has separate pages for phenobarbital and theophylline. Each drug page shows observed peak concentrations by subject and their relationship to weight. The image above is a companion browser preview.

## What counts as a record?

| Study | Subjects | Source records | Passed | For review | Pass rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Phenobarbital | 59 | 744 | 744 | 0 | 100.00% |
| Theophylline | 12 | 132 | 129 | 3 | 97.73% |
| **Total** | **71** | **876** | **873** | **3** | **99.66%** |

The phenobarbital study includes 589 dosing events and 155 concentration measurements. Counting every row as a blood sample would overstate the available measurements. The overall pass rate uses all 876 records as the denominator. It measures how often records met the validation rules.

## Architecture

```mermaid
flowchart TD
    A[Public study data] --> B[Python and SQL in Docker]
    B --> C[SQLite and curated CSV files]
    C --> D[Local Azurite integrity checks]
    A --> E[Databricks Bronze • raw records]
    E --> F[Silver • validate and classify]
    F --> G[Gold • study and subject summaries]
    G --> H[Reporting CSV exports]
    A --> I[Embedded study snapshots]
    I --> J[Power BI report]
```

The report uses embedded snapshots. Rerunning the Databricks export leaves the published report unchanged. The [Azure SDK pipeline](azure/azurite/blob_pipeline.py) uses a local Azurite emulator. Its verification run compared SHA-256 checksums for 13 files across four containers.

### Reproduce the workflow

1. Follow the [local ETL guide](docs/etl-architecture.md) or run the Docker commands below from the repository root.
2. For the lakehouse workflow, run [notebooks 01–06](databricks/notebooks) in order. After setup, place the two source CSVs in the raw files volume before running ingestion.
3. Compare the Gold summaries with the counts above. Notebook 05 demonstrates how a simulated review status change can be audited while preserving measured values. Notebook 06 exports the reporting tables.

```bash
docker compose build
docker compose run --rm pharma-etl
```

[GitHub Actions](https://github.com/jitendrasinghphd/pharma-scientific-data-analytics/actions) checks the local ETL pipeline. The Databricks notebooks, Azurite verification and Power BI report were run separately.

## Theophylline model validation

**Does the best model change when predicting concentrations for a new participant?**

Yes. With randomly split samples, an ensemble using time, weight and dose had the lowest mean absolute error. Holding out one participant at a time favored a simpler time spline (1.154 vs. 1.234 mg/L). The ensemble still did better for seven of twelve people. Two large misses explain the reversal.

![Model comparison and participant-level errors](validation.png)

[Model evaluation and scientific review](VALIDATION.md) · [Executed notebook](validation.ipynb) · [Python](evaluate_pk.py) · [Tests](test_pk.py)

## Theophylline data quality audit

**Which baseline records deserve a second look?**

**Three of 132 records** had positive concentrations at time zero. Subject 1 had the largest baseline at 0.74 mg/L. Preserve the values and check sampling times and prior exposure before considering any correction.

![Which baseline records deserve a second look?](figure.png)

[Notebook](walkthrough.ipynb) · [Analysis](analysis.py) · [Tests](test_analysis.py) · [Input](data.csv) · [Results](results.csv) · [Offline dashboard](dashboard.html)

## Study Data

[R datasets / Theoph](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/Theoph.html) via [Rdatasets](https://github.com/vincentarelbundock/Rdatasets/blob/master/csv/datasets/Theoph.csv). The rownames column is the export index. Twelve subjects, oral dose in mg/kg, weight in kg, time in hours and concentration in mg/L.

## Method

Run [four SQLite checks](audit.sql) on the source table. Flag incomplete records, implausible ranges, repeated subject–time pairs and positive baseline concentrations. Retain original row numbers for review.

## Interpretation

The positive baseline rule is an exploratory review criterion. These records alone cannot establish an error or its cause.

## Reproduce the analysis

Use Python 3.12 in a virtual environment from the repository root. The included data are sufficient to regenerate results.csv and figure.png.

```bash
python -m pip install -r requirements.txt
python analysis.py
python -m pytest -q test_analysis.py
```

Download dashboard.html and open locally to filter the included snapshot. The executed notebook uses the same analysis. Small numerical differences can occur across platforms.

---

[Jitendra Singh, PhD, MBA](https://github.com/jitendrasinghphd) · Portfolio analysis of published material.

# Theophylline pharmacokinetics | Model validation and data quality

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

## Containerized Pharmaceutical ETL Pipeline

This project includes automated pharmacokinetic data
validation, clinical event classification, relational
database development and reproducible Docker execution.

**[Technical documentation, architecture and scientific results](docs/etl-architecture.md)**

### Quick start

```bash
docker compose build
docker compose run --rm pharma-etl
```

### Selected results

- 132 Theophylline observations validated
- 744 Phenobarbital clinical events processed
- 59 subjects represented in the relational database
- 8 automated tests passed locally
- Cross-platform consistency verified for 3 curated CSV files

## Pharmaceutical Lakehouse and Clinical Analytics

Extended implementation using Databricks, PySpark, Delta Lake, Azure Storage emulation and Power BI.

**876 records | 71 study subjects | 99.66% validation pass rate**

![Clinical Analytics](docs/dashboard/Clinical_Data_Quality.png)

[Explore the architecture, scientific validation and dashboards](docs/pharmaceutical-lakehouse.md)

[Download Power BI report](powerbi/Pharmaceutical_Analytics_Dashboard.pbix)

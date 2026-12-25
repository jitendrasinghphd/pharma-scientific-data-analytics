# Pharmaceutical data quality

**Which incoming sample records need a second look?**

**25 of 246 records** require review. Site B contributes 14 flagged records. Review its duplicate identifiers first and keep both occurrences until their provenance is clear.

![Which incoming sample records need a second look? Synthetic demonstration.](figure.png)

**Interactive view** · Download [dashboard.html](dashboard.html) and open it locally. It contains the simulated results and works offline. Regenerating the CSV does not update this snapshot.

## Approach

Load a simulated delivery into SQLite, apply the rules in [audit.sql](audit.sql), then return one row per source record. Check duplicate keys, missing readings, negative values, unknown units and malformed dates. Treat ng/mL and µg/L as numerically equivalent.

[Executed notebook](walkthrough.ipynb) · [Analysis code](analysis.py) · [Tests](test_analysis.py) · [Input](data.csv) · [Output](results.csv)

## Data and assumptions

Seed 618. Site, sample, reading, unit and collected date describe simulated transfers. Repeated rows and malformed fields are deliberate. source_row counts from 1 excluding the header. ng_per_ml records a unit-compatible value. Check flagged before analysis.

## Reproduce the example

Use Python 3.12 in a virtual environment. Run these commands from the repository root. The script regenerates the example from its source and overwrites the two CSV files and chart.

```bash
python -m pip install -r requirements.txt
python analysis.py
python -m pytest -q test_analysis.py
```

The notebook uses the same functions. Open it with a Jupyter client using that environment. Small numerical differences can occur across platforms.

## Interpretation limits

This case assumes one measurement per site and sample. A production workflow would include visit and analyte identifiers and validate units against the assay specification. A flag is a review request, not evidence of misconduct.

---

[Jitendra Singh, PhD, MBA](https://github.com/jitendrasinghphd) · AI-assisted portfolio example using synthetic data. No employer, patient or proprietary records.

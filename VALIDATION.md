# When does a pharmacokinetic model generalize?

**For a new participant, I would start with the time spline.** It had the lowest mean absolute error (MAE) across held-out profiles. When I shuffled individual samples, the extra trees model using time, dose and weight came first instead.

![Average error by split and differences for each participant](validation.png)

[Executed notebook](validation.ipynb) · [Python](evaluate_pk.py) · [Predictions](predictions.csv) · [Metrics](metrics.csv) · [Tests](test_pk.py)

## Study Data

The [R Theoph study](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/Theoph.html) contains 11 plasma samples from each of 12 participants. The [SQL audit](audit.sql) flagged three positive time-zero concentrations. I retained them because a review flag alone does not establish an error. The source and units are documented in the [audit](README.md).

## Which split answers the question?

Each model predicts plasma concentration in mg/L. The random split uses 12 shuffled folds with seed 42. Every validation row belongs to a participant present in training. In leave-one-participant-out validation each fold holds out one complete profile. The model has no previous samples from that person. Both designs use 121 training observations per fold.

Weight and dose form 11 distinct pairs among 12 people. Even without identifiers, these features can distinguish most participants. Comparing the two tree models helps check whether their apparent benefit carries over to new people.

| Model | Random rows MAE | New participant MAE | New participant RMSE |
|---|---:|---:|---:|
| Training mean | 2.428 | 2.420 | 2.878 |
| Time spline with ridge regression | 1.132 | **1.154** | **1.470** |
| Extra trees with time alone | 1.230 | 1.236 | 1.552 |
| Extra trees with time, weight and dose | **1.116** | 1.234 | 1.672 |

All errors are in mg/L. MAE weights deviations linearly. Root mean squared error (RMSE) puts greater weight on larger misses. The random-row ranking here uses MAE. The spline already leads on random-row RMSE.

The fitted spline uses six quantile knots and ridge regularization. Each ensemble uses 150 trees with at least two observations per leaf. Settings are fixed across folds. The training data determine spline knots and scaling in each fold. No model uses concentration history, participant ID or row number.

## Scientific review exercise

These example claims are written for reviewer practice. They are not recorded model responses. Score one point each for identifying the relevant split, checking the numerical evidence and stating what remains uncertain.

| Claim to review | Reference judgment | Evidence |
|---|---|---|
| Adding weight and dose substantially improves predictions for new participants. | Unsupported | Tree MAE falls by 0.114 with random rows and only about 0.002 with participants held out. |
| The spline was more accurate for most participants. | Incorrect | The full tree model had lower MAE for seven participants. Larger misses on participants 1 and 6 affected the pooled result. |
| The spline leads only because baseline observations are included in scoring. | Incorrect | Scoring post-dose observations alone gives 1.254 for the spline versus 1.315 for the full tree model. The models were not refitted. |
| The study validates a dosing tool. | Unsupported | These are retrospective concentration estimates from 12 people. There is no external cohort or evaluation of dosing outcomes. |

## What I would test next

Freeze the comparison before evaluating a second cohort. Compare errors across sampling windows and report uncertainty by resampling participants together with their complete profiles. The current ranking is exploratory because the same folds informed model comparison and reporting.

## Reproduce

Run from the repository root in a clean Python 3.12 environment. The notebook also runs the analysis and plotting steps.

```bash
python -m pip install -r requirements-ml.txt
python evaluate_pk.py
python plot_pk.py
python -m pytest -q test_pk.py
```

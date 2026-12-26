"""Compare fixed regression models under two different prediction questions."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler

ROOT = Path(__file__).resolve().parent


def load(path=ROOT / "data.csv"):
    df = pd.read_csv(path)
    fields = ["Subject", "Time", "Dose", "Wt", "conc"]
    if not np.isfinite(df[fields]).all().all() or (df[fields] < 0).any().any():
        raise ValueError("Review missing, nonfinite or negative observations")
    if df.duplicated(["Subject", "Time"]).any():
        raise ValueError("Review duplicate participant and time")
    return df


def models():
    return {
        "Mean": (["Time"], DummyRegressor()),
        "Time spline": (["Time"], make_pipeline(
            SplineTransformer(n_knots=6, knots="quantile", include_bias=False),
            StandardScaler(), Ridge(alpha=1.0))),
        "Trees (time)": (["Time"], ExtraTreesRegressor(
            n_estimators=150, random_state=42, min_samples_leaf=2)),
        "Trees (all)": (["Time", "Wt", "Dose"], ExtraTreesRegressor(
            n_estimators=150, random_state=42, min_samples_leaf=2)),
    }


def splits(df, grouped=True):
    ids = df.Subject
    cv = LeaveOneGroupOut() if grouped else KFold(ids.nunique(), shuffle=True, random_state=42)
    for train, test in cv.split(df, groups=ids if grouped else None):
        if grouped and set(ids.iloc[train]).intersection(ids.iloc[test]):
            raise ValueError("Participant overlap")
        yield train, test


def evaluate(df, grouped=True):
    parts = []
    for fold, (train, test) in enumerate(splits(df, grouped), 1):
        a, b = df.iloc[train], df.iloc[test]
        for name, (features, model) in models().items():
            fitted = clone(model).fit(a[features], a.conc)
            pred = fitted.predict(b[features])
            parts.append(b.assign(model=name, fold=fold, prediction=pred,
                                  seen=b.Subject.isin(a.Subject),
                                  split="New participant" if grouped else "Random rows"))
    out = pd.concat(parts, ignore_index=True)
    out["error"] = out.prediction - out.conc
    return out


def metrics(out):
    return (out.assign(absolute=out.error.abs(), squared=out.error**2)
            .groupby(["split", "model"], sort=False)
            .agg(MAE=("absolute", "mean"), RMSE=("squared", lambda s: np.sqrt(s.mean())),
                 bias=("error", "mean"), overlap=("seen", "mean")))


def run():
    df = load()
    out = pd.concat([evaluate(df), evaluate(df, False)], ignore_index=True)
    out.to_csv(ROOT / "predictions.csv", index=False, float_format="%.10g")
    scores = metrics(out)
    scores.to_csv(ROOT / "metrics.csv", float_format="%.6f")
    print(scores.round(3))
    return out


if __name__ == "__main__":
    run()

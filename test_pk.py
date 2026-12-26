import pandas as pd
import numpy as np
import pytest
from evaluate_pk import load, splits, models, metrics, ROOT, evaluate


def test_each_participant_is_held_out_once():
    data = load()
    held = []
    for train, test in splits(data):
        assert set(data.Subject.iloc[train]).isdisjoint(data.Subject.iloc[test])
        assert data.Subject.iloc[test].nunique() == 1
        held.extend(test)
    assert sorted(held) == list(range(len(data)))


@pytest.mark.parametrize("issue", ["duplicate", "missing", "negative"])
def test_reject_bad_input(tmp_path, issue):
    d = load()
    if issue == "duplicate":
        d = pd.concat([d, d.iloc[:1]])
    else:
        d.loc[0, "Time"] = np.nan if issue == "missing" else -1.
    path = tmp_path / "bad.csv"
    d.to_csv(path, index=False)
    with pytest.raises(ValueError):
        load(path)


def test_no_identifier_or_outcome():
    for features, _ in models().values():
        assert set(features) <= {"Time", "Dose", "Wt"}


def test_metrics_on_known_errors():
    d = pd.DataFrame(dict(split=["A"]*2, model=["B"]*2, error=[-3, 1], seen=[0, 0]))
    assert np.allclose(metrics(d).iloc[0], [2, np.sqrt(5), -1, 0])


def test_held_out_targets_do_not_change_predictions():
    d = load().query("Subject <= 3").copy()
    before = evaluate(d)
    d.loc[d.Subject == 1, "conc"] += 20
    after = evaluate(d)
    np.testing.assert_allclose(before.query("Subject==1").prediction,
                               after.query("Subject==1").prediction)


def test_saved_results():
    out = pd.read_csv(ROOT / "predictions.csv")
    assert out.groupby(["split", "model", "rownames"]).size().eq(1).all()
    assert len(out) == 2 * len(models()) * len(load())
    assert not out.query("split=='New participant'").seen.any()
    np.testing.assert_allclose(metrics(out), pd.read_csv(ROOT / "metrics.csv", index_col=[0,1]),
                               atol=1e-6)

from analysis import *


def test_trace():
    d = simulate()
    r = audit(d)
    assert len(d) == len(r) and r.source_row.is_unique
    assert r.duplicate_key.sum() == 12
    assert r.flagged.sum() == 25


def test_overlap():
    d = simulate()
    d.loc[0, ["reading", "unit", "collected"]] = [-1, "?", "bad"]
    row = audit(d).iloc[0]
    assert row.flagged == 1 and row.negative + row.bad_unit + row.bad_date == 3
    assert pd.isna(row.ng_per_ml)


def test_units():
    r = audit(simulate())
    assert (r.query("unit=='µg/L' and flagged==0").eval("reading==ng_per_ml")).all()

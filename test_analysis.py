import pytest
from analysis import *

x = pd.read_csv("data.csv")
r = pd.read_csv("results.csv")


def test_0():
    assert set(audit(x).query("review==1").Subject) == {1, 7, 10}


def test_1():
    assert audit(pd.concat([x, x.iloc[:1]])).repeated_key.sum() == 2


def test_2():
    z = x.copy()
    z.loc[1, "conc"] = np.nan
    assert audit(z).incomplete.sum() == 1

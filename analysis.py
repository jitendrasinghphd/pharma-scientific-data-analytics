"""Reproduce the synthetic study. Run from the repository root."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, SEA, GOLD, RED, GRAY = "#142f49", "#007f78", "#c77b17", "#bd4961", "#637789"


def canvas(kicker, title):
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.titleweight": "bold",
            "axes.titlecolor": INK,
            "axes.titlepad": 14,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#c7d4dc",
            "xtick.color": GRAY,
            "ytick.color": GRAY,
            "axes.axisbelow": True,
        }
    )
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6))
    fig.subplots_adjust(left=0.093, right=0.95, top=0.70, bottom=0.18, wspace=0.33)
    fig.text(0.045, 0.92, kicker.upper(), color=SEA, weight="bold", fontsize=11)
    fig.text(0.95, 0.92, "SYNTHETIC DATA", color=GRAY, ha="right", fontsize=10)
    fig.text(0.045, 0.815, title, weight="bold", fontsize=21)
    for ax in (a, b):
        ax.grid(axis="y", color="#e6edf0")
    return fig, a, b


def finish(fig, note):
    fig.text(0.045, 0.032, note, fontsize=10, color=GRAY)
    fig.savefig("figure.png", dpi=135, facecolor="white")
    plt.close(fig)


import sqlite3


def simulate():
    rng = np.random.default_rng(618)
    rows = []
    for site in "ABC":
        for i in range(1, 81):
            v = rng.lognormal(2, 0.42)
            unit = "ng/mL" if i % 3 else "µg/L"
            rows.append([site, f"{site}{i:03}", v, unit, "2026-03-01"])
    df = pd.DataFrame(rows, columns=["site", "sample", "reading", "unit", "collected"])
    df.loc[[4, 104, 111, 167], "reading"] = None
    df.loc[[25, 122, 178], "reading"] = -1
    df.loc[[108, 139, 159, 205], "unit"] = "unknown"
    df.loc[[19, 191], "collected"] = "invalid"
    return pd.concat([df, df.iloc[[2, 92, 94, 97, 113, 212]]], ignore_index=True)


def audit(df):
    """Keep every source row, including both sides of duplicate keys."""
    with sqlite3.connect(":memory:") as db:
        df.to_sql("raw", db, index=False)
        sql = Path(__file__).with_name("audit.sql").read_text()
        return pd.read_sql_query(sql, db)


def run():
    raw = simulate()
    raw.to_csv("data.csv", index=False)
    out = audit(raw)
    out.to_csv("results.csv", index=False)
    rate = out.groupby("site").flagged.mean() * 100
    counts = out[
        ["duplicate_key", "missing_value", "negative", "bad_unit", "bad_date"]
    ].sum()
    fig, a, b = canvas(
        "02    /    Research data quality", "Where should a data reviewer start?"
    )
    a.bar(rate.index, rate, color=[INK, RED, SEA], width=0.55)
    a.set(
        title="Records requiring review",
        ylabel="Share of site records (%)",
        xlabel="Source site",
        ylim=(0, rate.max() * 1.24),
    )
    for i, v in enumerate(rate):
        a.text(i, v + 0.5, f"{v:.1f}%", ha="center")
    b.barh(
        ["Date", "Unit", "Negative", "Missing", "Duplicate"],
        counts.values[::-1],
        color=SEA,
        height=0.53,
    )
    b.set(title="Flags across all sites", xlabel="Rows affected")
    finish(
        fig,
        "Duplicate keys flag every occurrence. A record may have multiple flags. No rows are deleted or silently repaired.",
    )
    return out[out.flagged == 1].head(8)


if __name__ == "__main__":
    print(run().to_string(index=False))

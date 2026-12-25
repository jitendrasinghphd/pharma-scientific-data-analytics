"""Reproduce the study analysis. Run from the repository root."""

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
    fig.text(0.95, 0.92, "STUDY DATA", color=GRAY, ha="right", fontsize=10)
    fig.text(0.045, 0.815, title, weight="bold", fontsize=21)
    for ax in (a, b):
        ax.grid(axis="y", color="#e6edf0")
    return fig, a, b


def finish(fig, note):
    fig.text(0.045, 0.032, note, fontsize=10, color=GRAY)
    fig.savefig("figure.png", dpi=135, facecolor="white")
    plt.close(fig)


import sqlite3


def audit(x):
    with sqlite3.connect(":memory:") as db:
        x.to_sql("raw", db, index=False)
        return pd.read_sql(Path("audit.sql").read_text(), db)


def run():
    r = audit(pd.read_csv("data.csv"))
    r.to_csv("results.csv", index=False)
    fig, a, b = canvas(
        "02    /    Scientific data quality", "Theophylline records for baseline review"
    )
    z = r.query("Time == 0")
    a.bar(z.Subject, z.conc, color=SEA)
    a.set(
        xticks=z.Subject,
        xlabel="Subject",
        ylabel="Concentration (mg/L)",
        title="Measurements at hour zero",
    )
    for i, g in r.groupby("Subject"):
        b.plot(
            g.Time,
            g.conc,
            color=SEA if g.review.any() else "#adbfce",
            alpha=0.83,
            lw=1.6,
        )
    b.set(
        title="Profiles with flagged baselines in teal",
        xlabel="Time (h)",
        ylabel="Concentration (mg/L)",
    )
    finish(
        fig,
        "R datasets / Theoph    •    Retain all observations. A positive baseline prompts review of timing and prior exposure.",
    )
    return r


if __name__ == "__main__":
    print(run().head())

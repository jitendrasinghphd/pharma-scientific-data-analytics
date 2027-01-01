import pandas as pd
from pathlib import Path

df = pd.read_csv("data/processed/phenobarbital_events.csv")

output = Path("data/curated")
output.mkdir(parents=True, exist_ok=True)

subjects = df[
    ["Study_ID", "Subject", "Wt", "Apgar", "ApgarInd"]
].drop_duplicates()

if subjects.duplicated(["Study_ID", "Subject"]).any():
    raise ValueError("Conflicting subject characteristics detected")

dosing = df.loc[
    df["Event_Type"] == "DOSING",
    ["Study_ID", "Subject", "rownames", "time", "dose"]
].copy()

measurements = df.loc[
    df["Event_Type"] == "CONCENTRATION",
    ["Study_ID", "Subject", "rownames", "time", "conc"]
].copy()

if len(dosing) + len(measurements) != len(df):
    raise ValueError("Unclassified events require review")

subjects.to_csv(output / "subjects.csv", index=False)
dosing.to_csv(output / "dosing_events.csv", index=False)
measurements.to_csv(output / "pk_measurements.csv", index=False)

print("DATABASE NORMALIZATION COMPLETE")
print("Subjects:", len(subjects))
print("Dosing events:", len(dosing))
print("PK measurements:", len(measurements))
print("Total clinical events:", len(dosing)+len(measurements))

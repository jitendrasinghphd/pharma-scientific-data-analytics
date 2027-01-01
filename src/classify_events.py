import pandas as pd
import numpy as np

df = pd.read_csv("data/raw/phenobarbital.csv")

conditions = [
    df["dose"].notna() & df["conc"].isna(),
    df["dose"].isna() & df["conc"].notna(),
    df["dose"].notna() & df["conc"].notna()
]

labels = [
    "DOSING",
    "CONCENTRATION",
    "BOTH_RECORDED"
]

df["Event_Type"] = np.select(
    conditions, labels, default="MISSING_BOTH"
)

df["Study_ID"] = "PHENO-PK-001"

df.to_csv("data/processed/phenobarbital_events.csv", index=False)

print("CLINICAL EVENT CLASSIFICATION")
print(df["Event_Type"].value_counts())
print("\nTotal records:", len(df))
print("Unique subjects:", df["Subject"].nunique())
print("Ambiguous records:", df["Event_Type"].isin(["BOTH_RECORDED","MISSING_BOTH"]).sum())

import sqlite3
import pandas as pd

def test_subject_count():
    df = pd.read_csv("data/curated/subjects.csv")
    assert len(df) == 59

def test_dosing_count():
    df = pd.read_csv("data/curated/dosing_events.csv")
    assert len(df) == 589

def test_measurement_count():
    df = pd.read_csv("data/curated/pk_measurements.csv")
    assert len(df) == 155

def test_unique_subjects():
    df = pd.read_csv("data/curated/subjects.csv")
    assert not df.duplicated(["Study_ID","Subject"]).any()

def test_positive_doses():
    df = pd.read_csv("data/curated/dosing_events.csv")
    assert (df["dose"] > 0).all()

def test_valid_concentrations():
    df = pd.read_csv("data/curated/pk_measurements.csv")
    assert (df["conc"] >= 0).all()

def test_foreign_keys():
    conn = sqlite3.connect("data/curated/clinical_studies.db")
    errors = conn.execute("PRAGMA foreign_key_check").fetchall()
    conn.close()
    assert len(errors) == 0

def test_join_accuracy():
    df = pd.read_csv("reports/subject_pk_summary.csv")
    assert len(df) == 59
    assert df["Dose_Count"].sum() == 589
    assert df["Sample_Count"].sum() == 155

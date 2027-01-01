import sqlite3
import pandas as pd

conn = sqlite3.connect("data/curated/clinical_studies.db")
conn.execute("PRAGMA foreign_keys = ON")

subjects = pd.read_csv("data/curated/subjects.csv")
dosing = pd.read_csv("data/curated/dosing_events.csv")
pk = pd.read_csv("data/curated/pk_measurements.csv")

with conn:
    conn.execute("BEGIN")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS subjects (
        Study_ID TEXT NOT NULL,
        Subject INTEGER NOT NULL,
        Wt REAL NOT NULL CHECK(Wt > 0),
        Apgar INTEGER,
        ApgarInd TEXT,
        PRIMARY KEY (Study_ID, Subject)
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS dosing_events (
        Study_ID TEXT NOT NULL,
        Subject INTEGER NOT NULL,
        rownames INTEGER NOT NULL,
        time REAL NOT NULL,
        dose REAL NOT NULL CHECK(dose > 0),
        PRIMARY KEY (Study_ID, rownames),
        FOREIGN KEY (Study_ID, Subject)
        REFERENCES subjects(Study_ID, Subject)
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS pk_measurements (
        Study_ID TEXT NOT NULL,
        Subject INTEGER NOT NULL,
        rownames INTEGER NOT NULL,
        time REAL NOT NULL,
        conc REAL NOT NULL CHECK(conc >= 0),
        PRIMARY KEY (Study_ID, rownames),
        FOREIGN KEY (Study_ID, Subject)
        REFERENCES subjects(Study_ID, Subject)
    )
    """)

    for table in ["dosing_events","pk_measurements","subjects"]:
        conn.execute(
            f"DELETE FROM {table} WHERE Study_ID = ?",
            ("PHENO-PK-001",)
        )

    for table, df in [
        ("subjects", subjects),
        ("dosing_events", dosing),
        ("pk_measurements", pk)
    ]:
        rows = df.astype(object).where(df.notna(), None)
        conn.executemany(
            f"INSERT INTO {table} VALUES (?,?,?,?,?)",
            rows.itertuples(index=False, name=None)
        )

    errors = conn.execute("PRAGMA foreign_key_check").fetchall()

    if errors:
        raise ValueError("Referential integrity failed")

print("RELATIONAL DATABASE CREATED")

for table in ["subjects","dosing_events","pk_measurements"]:
    count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]
    print(table, count)

print("Foreign key violations:", len(errors))
print("Referential integrity: PASSED")

conn.close()

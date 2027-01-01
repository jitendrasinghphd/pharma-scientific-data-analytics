import sqlite3
import pandas as pd

conn = sqlite3.connect("data/curated/clinical_studies.db")

query = """
WITH dose_summary AS (
    SELECT Study_ID, Subject,
           COUNT(*) AS Dose_Count
    FROM dosing_events
    GROUP BY Study_ID, Subject
),
pk_summary AS (
    SELECT Study_ID, Subject,
           COUNT(*) AS Sample_Count,
           ROUND(AVG(conc), 2) AS Mean_Concentration,
           MAX(conc) AS Observed_Cmax
    FROM pk_measurements
    GROUP BY Study_ID, Subject
)
SELECT s.Study_ID, s.Subject, s.Wt, s.Apgar,
       COALESCE(d.Dose_Count, 0) AS Dose_Count,
       COALESCE(p.Sample_Count, 0) AS Sample_Count,
       p.Mean_Concentration,
       p.Observed_Cmax
FROM subjects s
LEFT JOIN dose_summary d
ON s.Study_ID = d.Study_ID AND s.Subject = d.Subject
LEFT JOIN pk_summary p
ON s.Study_ID = p.Study_ID AND s.Subject = p.Subject
WHERE s.Study_ID = 'PHENO-PK-001'
ORDER BY s.Subject
"""

df = pd.read_sql_query(query, conn)

df.to_csv("reports/subject_pk_summary.csv", index=False)

print("SUBJECT LEVEL PK SUMMARY")
print(df.head(10).to_string(index=False))
print("\nTotal subjects:", len(df))
print("Total dosing events:", df["Dose_Count"].sum())
print("Total PK measurements:", df["Sample_Count"].sum())

conn.close()

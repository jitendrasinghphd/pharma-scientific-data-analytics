import pandas as pd

df = pd.read_csv("reports/flagged_records.csv")

def identify_issue(row):
    issues = []
    if row["check_baseline"] == 1:
        issues.append("Positive baseline concentration")
    if row["repeated_key"] == 1:
        issues.append("Duplicate subject-time record")
    if row["invalid_range"] == 1:
        issues.append("Invalid measurement range")
    if row["incomplete"] == 1:
        issues.append("Missing required information")
    return "; ".join(issues)

df["Query_ID"] = df["rownames"].apply(lambda x: f"QC-{x:04d}")
df["Issue"] = df.apply(identify_issue, axis=1)
df["Review_Status"] = "OPEN"
df["Reviewer"] = ""
df["Resolution"] = ""
df["Review_Date"] = ""

df.to_csv("reports/review_queue_initial.csv", index=False)

print("SCIENTIFIC DATA REVIEW QUEUE")
print(df[["Query_ID","Subject","Time","conc","Issue","Review_Status"]].to_string(index=False))
print("\nTotal open queries:", len(df))

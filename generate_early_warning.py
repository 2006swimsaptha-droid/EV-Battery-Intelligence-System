
import pandas as pd
import numpy as np
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR

print("======================================")
print(" BATTERY EARLY WARNING SYSTEM")
print("======================================")

# -----------------------------------
# 1. LOAD EXISTING RESULTS
# -----------------------------------

cycle_df = pd.read_csv(PROJECT_DIR / "battery_cycle_summary.csv")

risk_df = pd.read_csv(PROJECT_DIR / "battery_degradation_risk_results.csv")

mismatch_df = pd.read_csv(
    PROJECT_DIR / "battery_mismatch_detection_results.csv"
)

# -----------------------------------
# 2. BATTERY HEALTH ANALYSIS
# -----------------------------------

health_df = cycle_df.copy()

health_df["Capacity_Ah"] = pd.to_numeric(
    health_df["Capacity_Ah"], errors="coerce"
)

health_df["Cycle_Number"] = pd.to_numeric(
    health_df["Cycle_Number"], errors="coerce"
)

if "Cycle_Type" in health_df.columns:
    discharge_df = health_df[
        health_df["Cycle_Type"].astype(str).str.contains(
            "discharge", case=False, na=False
        )
    ].copy()

    if not discharge_df.empty:
        health_df = discharge_df

health_df = health_df.dropna(
    subset=["Cell_ID", "Cycle_Number", "Capacity_Ah"]
)

health_df = health_df[
    health_df["Capacity_Ah"] > 0
]

health_records = []

for cell_id, group in health_df.groupby("Cell_ID"):

    group = group.sort_values("Cycle_Number")

    baseline = group.head(5)["Capacity_Ah"].median()

    latest = group.iloc[-1]["Capacity_Ah"]

    if baseline > 0:
        retention = (latest / baseline) * 100
    else:
        retention = np.nan

    health_records.append({
        "Cell_ID": cell_id,
        "Baseline_Capacity_Ah": baseline,
        "Latest_Capacity_Ah": latest,
        "Capacity_Retention_Percent": retention
    })

health_summary = pd.DataFrame(health_records)

# -----------------------------------
# 3. DEGRADATION RISK SUMMARY
# -----------------------------------

risk_df["Cycle_Number"] = pd.to_numeric(
    risk_df["Cycle_Number"], errors="coerce"
)

risk_df["Risk_Probability"] = pd.to_numeric(
    risk_df["Risk_Probability"], errors="coerce"
)

risk_df = risk_df.dropna(
    subset=["Cell_ID", "Cycle_Number", "Risk_Probability"]
)

risk_summary = risk_df.sort_values(
    "Cycle_Number"
).groupby("Cell_ID").agg(
    Average_Risk_Score=("Risk_Probability", "mean"),
    Latest_Risk_Score=("Risk_Probability", "last"),
    Latest_Risk_Status=("Risk_Status", "last"),
    High_Risk_Records=(
        "Risk_Status",
        lambda x: (x == "HIGH RISK").sum()
    )
).reset_index()

# -----------------------------------
# 4. MISMATCH SUMMARY
# -----------------------------------

mismatch_summary = mismatch_df[
    ["Cell_ID", "Anomaly_Score", "Mismatch_Status"]
].copy()

# -----------------------------------
# 5. COMBINE ALL RESULTS
# -----------------------------------

warning_df = health_summary.merge(
    risk_summary,
    on="Cell_ID",
    how="outer"
)

warning_df = warning_df.merge(
    mismatch_summary,
    on="Cell_ID",
    how="outer"
)

# -----------------------------------
# 6. CHECK DATA AVAILABILITY
# -----------------------------------

warning_df["Health_Data_Available"] = (
    warning_df["Capacity_Retention_Percent"].notna()
)

warning_df["Risk_Data_Available"] = (
    warning_df["Latest_Risk_Status"].notna()
)

warning_df["Mismatch_Data_Available"] = (
    warning_df["Mismatch_Status"].notna()
)

warning_df["Available_Indicators"] = (
    warning_df["Health_Data_Available"].astype(int)
    + warning_df["Risk_Data_Available"].astype(int)
    + warning_df["Mismatch_Data_Available"].astype(int)
)

# -----------------------------------
# 7. GENERATE WARNING FLAGS
# -----------------------------------

warning_df["Health_Flag"] = (
    warning_df["Health_Data_Available"]
    & (warning_df["Capacity_Retention_Percent"] < 80)
)

warning_df["Degradation_Flag"] = (
    warning_df["Risk_Data_Available"]
    & (warning_df["Latest_Risk_Status"] == "HIGH RISK")
)

warning_df["Mismatch_Flag"] = (
    warning_df["Mismatch_Data_Available"]
    & (warning_df["Mismatch_Status"] == "POTENTIAL MISMATCH")
)

warning_df["Warning_Count"] = (
    warning_df["Health_Flag"].astype(int)
    + warning_df["Degradation_Flag"].astype(int)
    + warning_df["Mismatch_Flag"].astype(int)
)

# -----------------------------------
# 8. WARNING PRIORITY
# -----------------------------------

def assign_warning(row):

    if row["Available_Indicators"] < 3:
        return "INSUFFICIENT DATA"

    elif row["Warning_Count"] >= 2:
        return "HIGH PRIORITY REVIEW"

    elif row["Warning_Count"] == 1:
        return "ATTENTION REQUIRED"

    else:
        return "NORMAL SCREENING"

warning_df["Warning_Level"] = warning_df.apply(
    assign_warning, axis=1
)


# -----------------------------------
# 8. SAVE RESULTS
# -----------------------------------

warning_df = warning_df.sort_values(
    ["Warning_Count", "Average_Risk_Score"],
    ascending=[False, False],
    na_position="last"
)

warning_df.to_csv(
    PROJECT_DIR / "battery_early_warning_report.csv",
    index=False
)

# -----------------------------------
# 9. DISPLAY SUMMARY
# -----------------------------------

print("\nEARLY WARNING SUMMARY")
print("--------------------------------------")

print(
    warning_df["Warning_Level"].value_counts()
)

print("\nCELL-WISE WARNING RESULTS")
print("--------------------------------------")

print(
    warning_df[
        [
            "Cell_ID",
            "Capacity_Retention_Percent",
            "Latest_Risk_Status",
           "Mismatch_Status",
           "Available_Indicators",
           "Warning_Count",
           "Warning_Level"
 
        ]
    ].to_string(index=False)
)

print("\nSaved:")
print(PROJECT_DIR / "battery_early_warning_report.csv")

print("\nEarly Warning System Completed!")

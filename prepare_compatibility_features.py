from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
SOURCE_PATH = BASE_DIR / "battery_cycle_summary.csv"
OUTPUT_PATH = BASE_DIR / "battery_compatibility_features_raw.csv"

df = pd.read_csv(SOURCE_PATH)

numeric_cols = [
    "Capacity_Ah",
    "Voltage_Mean",
    "Temperature_Mean",
    "Re",
    "Rct",
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

for col in numeric_cols:
    df.loc[~np.isfinite(df[col]), col] = np.nan

discharge = df[df["Cycle_Type"] == "discharge"].copy()
charge = df[df["Cycle_Type"] == "charge"].copy()
impedance = df[df["Cycle_Type"] == "impedance"].copy()

capacity_features = discharge.groupby("Cell_ID", dropna=False)["Capacity_Ah"].agg(
    Capacity_Mean="mean",
    Capacity_Std="std",
)

capacity_features["Capacity_CV"] = (
    capacity_features["Capacity_Std"]
    / capacity_features["Capacity_Mean"].replace(0, np.nan)
)

operating_features = pd.concat([charge, discharge]).groupby(
    "Cell_ID", dropna=False
).agg(
    Voltage_Mean=("Voltage_Mean", "mean"),
    Temperature_Mean=("Temperature_Mean", "mean"),
)

impedance_features = impedance.groupby("Cell_ID", dropna=False).agg(
    Re_Median=("Re", "median"),
    Rct_Median=("Rct", "median"),
)

features = (
    capacity_features
    .join(operating_features)
    .join(impedance_features)
)

features.to_csv(OUTPUT_PATH)

print("\n========== FEATURE DATASET ==========")
print(features.head(10))
print("\nDataset shape:", features.shape)
print("\nMissing values:")
print(features.isna().sum())
print("\nFeature statistics:")
print(features.describe())
print("\nSaved:", OUTPUT_PATH.name)

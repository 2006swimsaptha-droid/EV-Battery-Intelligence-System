from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

FEATURE_PATH = BASE_DIR / "battery_compatibility_features_raw.csv"
MODEL_PATH = BASE_DIR / "battery_compatibility_model.pkl"
SCALER_PATH = BASE_DIR / "battery_compatibility_scaler.pkl"
OUTPUT_PATH = BASE_DIR / "battery_compatibility_predictions.csv"

for path in (FEATURE_PATH, MODEL_PATH, SCALER_PATH):
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

df = pd.read_csv(FEATURE_PATH)
model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

features = [
    "Capacity_Mean",
    "Capacity_CV",
    "Voltage_Mean",
    "Temperature_Mean",
    "Re_Median",
    "Rct_Median",
]

missing_features = [column for column in features if column not in df.columns]
if missing_features:
    raise KeyError(f"Missing required feature columns: {missing_features}")

X = df[features].copy()
X = X.apply(pd.to_numeric, errors="coerce")

valid = (
    np.isfinite(X).all(axis=1)
    & X["Capacity_Mean"].gt(0)
    & X["Voltage_Mean"].between(2.5, 4.5)
    & X["Re_Median"].gt(0)
    & X["Re_Median"].le(1)
    & X["Rct_Median"].gt(0)
    & X["Rct_Median"].le(1)
)

X_valid = X.loc[valid].copy()

if X_valid.empty:
    results = pd.DataFrame(columns=["Cell_ID", "Compatibility_Group"])
else:
    X_scaled = scaler.transform(X_valid)
    groups = model.predict(X_scaled)
    results = df.loc[valid, ["Cell_ID"]].copy()
    results["Compatibility_Group"] = groups

results.to_csv(OUTPUT_PATH, index=False)

print("\n========== COMPATIBILITY PREDICTIONS ==========")
print(results.to_string(index=False))
print("\nTotal cells:", len(df))
print("Screened cells:", len(results))
print("Excluded cells:", len(df) - len(results))
print("\nCells in each compatibility group:")
print(results["Compatibility_Group"].value_counts().sort_index())
print("\nSaved:", OUTPUT_PATH.name)

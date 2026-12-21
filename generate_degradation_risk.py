
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "battery_cycle_summary.csv"
MODEL_PATH = BASE_DIR / "battery_degradation_prediction_model.pkl"
OUTPUT_PATH = BASE_DIR / "battery_degradation_risk_results.csv"

# Check required files
for path in [DATA_PATH, MODEL_PATH]:
    if not path.exists():
        raise FileNotFoundError(f"Missing required file: {path.name}")

print("\n========== DEGRADATION RISK GENERATION ==========")

# Load data and existing model
df = pd.read_csv(DATA_PATH)
model = joblib.load(MODEL_PATH)

# Keep discharge cycle records
df["Cycle_Type"] = df["Cycle_Type"].astype(str)
df = df[df["Cycle_Type"].str.contains("discharge", case=False)].copy()

df = df.sort_values(["Cell_ID", "Cycle_Number"])

# Prepare model features
df["Capacity_Rolling_Mean"] = (
    df.groupby("Cell_ID")["Capacity_Ah"]
    .transform(lambda x: x.rolling(5, min_periods=1).mean())
)

df["Capacity_Change"] = (
    df.groupby("Cell_ID")["Capacity_Ah"].diff().fillna(0)
)

features = [
    "Capacity_Ah",
    "Capacity_Rolling_Mean",
    "Capacity_Change",
    "Voltage_Mean",
    "Voltage_Std",
    "Current_Mean",
    "Current_Std",
    "Temperature_Mean",
    "Temperature_Std",
    "Cycle_Number",
]

# Convert features to numeric
X = df[features].apply(pd.to_numeric, errors="coerce")

# Predict using the existing model
classifier = model.named_steps["classifier"]
classes = list(classifier.classes_)

if 1 not in classes:
    raise ValueError(
        f"Expected binary classes 0 and 1, but found {classes}. "
        "Check the model's original class mapping before assigning risk."
    )

probabilities = model.predict_proba(X)
high_risk_index = classes.index(1)

df["Risk_Probability"] = probabilities[:, high_risk_index] * 100

df["Risk_Status"] = np.where(
    df["Risk_Probability"] >= 50,
    "HIGH RISK",
    "NORMAL"
)

# Save results
results = df[
    [
        "Cell_ID",
        "Cycle_Number",
        "Capacity_Ah",
        "Risk_Probability",
        "Risk_Status",
    ]
].copy()

results.to_csv(OUTPUT_PATH, index=False)

print("\nRisk Status Summary:")
print(results["Risk_Status"].value_counts())

print("\nTotal predictions:", len(results))
print("Average risk score:", round(results["Risk_Probability"].mean(), 2))
print("\nSaved:", OUTPUT_PATH.name)
print("\n========== COMPLETED ==========")

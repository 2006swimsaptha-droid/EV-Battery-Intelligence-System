from itertools import combinations
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
FEATURE_PATH = BASE_DIR / "battery_compatibility_features_raw.csv"
PREDICTION_PATH = BASE_DIR / "battery_compatibility_predictions.csv"
SCALER_PATH = BASE_DIR / "battery_compatibility_scaler.pkl"
OUTPUT_PATH = BASE_DIR / "battery_pairwise_compatibility_scores.csv"

for path in (FEATURE_PATH, PREDICTION_PATH, SCALER_PATH):
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

df = pd.read_csv(FEATURE_PATH)
predictions = pd.read_csv(PREDICTION_PATH)
data = df.merge(predictions, on="Cell_ID", how="inner")

features = [
    "Capacity_Mean",
    "Capacity_CV",
    "Voltage_Mean",
    "Temperature_Mean",
    "Re_Median",
    "Rct_Median",
]

missing_features = [column for column in features if column not in data.columns]
if missing_features:
    raise KeyError(f"Missing required feature columns: {missing_features}")

scaler = joblib.load(SCALER_PATH)
X_scaled = scaler.transform(data[features])

data_scaled = pd.DataFrame(X_scaled, columns=features, index=data.index)
data_scaled["Cell_ID"] = data["Cell_ID"].values
data_scaled["Compatibility_Group"] = data["Compatibility_Group"].values

results = []

for group in sorted(data_scaled["Compatibility_Group"].unique()):
    group_data = data_scaled[data_scaled["Compatibility_Group"] == group]

    for cell_a, cell_b in combinations(group_data.to_dict("records"), 2):
        values_a = np.array([cell_a[column] for column in features])
        values_b = np.array([cell_b[column] for column in features])
        distance = np.linalg.norm(values_a - values_b)
        score = 100 / (1 + distance)

        results.append({
            "Cell_A": cell_a["Cell_ID"],
            "Cell_B": cell_b["Cell_ID"],
            "Compatibility_Group": group,
            "Euclidean_Distance": distance,
            "Compatibility_Score": score,
        })

scores = pd.DataFrame(results)

if scores.empty:
    print("No cell pairs were available for scoring.")
else:
    scores = scores.sort_values(
        by="Compatibility_Score",
        ascending=False,
    )

scores.to_csv(OUTPUT_PATH, index=False)

print("\n========== PAIRWISE COMPATIBILITY RESULTS ==========")
if not scores.empty:
    print("\nTop 15 most similar cell pairs:")
    print(scores.head(15).to_string(index=False))
print("\nTotal cell pairs:", len(scores))
if not scores.empty:
    print("\nAverage compatibility score:")
    print(round(scores["Compatibility_Score"].mean(), 2))
print("\nSaved:", OUTPUT_PATH.name)

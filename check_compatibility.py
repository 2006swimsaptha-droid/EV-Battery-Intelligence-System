from pathlib import Path

import joblib
import pandas as pd
import sklearn

BASE_DIR = Path(__file__).resolve().parent

print("SCIKIT-LEARN VERSION:", sklearn.__version__)

model = joblib.load(BASE_DIR / "battery_compatibility_model.pkl")
scaler = joblib.load(BASE_DIR / "battery_compatibility_scaler.pkl")
df = pd.read_csv(BASE_DIR / "battery_cycle_summary.csv")

print("\n========== MODEL DETAILS ==========")
print("Model type:", type(model).__name__)
print("Number of clusters:", model.n_clusters)
print("Number of input features:", model.n_features_in_)

if hasattr(model, "feature_names_in_"):
    print("\nExpected model features:")
    print(model.feature_names_in_.tolist())
else:
    print("\nExpected model features:")
    print("Not stored in this fitted model")

print("\nScaler type:", type(scaler).__name__)

if hasattr(scaler, "feature_names_in_"):
    print("\nScaler expected features:")
    print(scaler.feature_names_in_.tolist())
else:
    print("\nScaler expected features:")
    print("Not stored in this fitted scaler")

print("\n========== DATASET DETAILS ==========")
print("Dataset shape:", df.shape)

print("\nCycle types:")
print(df["Cycle_Type"].value_counts(dropna=False))

columns = [
    "Capacity_Ah",
    "Voltage_Mean",
    "Temperature_Mean",
    "Re",
    "Rct",
]
available_columns = [column for column in columns if column in df.columns]

print("\nAvailable raw feature statistics:")
print(df[available_columns].describe())

print("\nMissing values:")
print(df[available_columns].isna().sum())

print("\n========== MODEL CLUSTER CENTERS ==========")
print(model.cluster_centers_)

print("\nCompatibility model inspection completed!")

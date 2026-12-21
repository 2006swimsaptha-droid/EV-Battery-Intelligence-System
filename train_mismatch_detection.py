
import pandas as pd
import numpy as np
import joblib

from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline

print("======================================")
print(" BATTERY MISMATCH DETECTION MODEL")
print("======================================")

# Step 1: Load battery features
df = pd.read_csv("battery_compatibility_features_raw.csv")

print("\nOriginal Dataset Shape:", df.shape)

# Step 2: Select model features
features = [
    "Capacity_Mean",
    "Capacity_CV",
    "Voltage_Mean",
    "Temperature_Mean",
    "Re_Median",
    "Rct_Median"
]

# Step 3: Convert feature columns to numeric
for col in features:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Step 4: Remove invalid records
df = df.replace([np.inf, -np.inf], np.nan)

df = df.dropna(subset=features)

df = df[
    (df["Capacity_Mean"] > 0) &
    (df["Voltage_Mean"].between(2.5, 4.5)) &
    (df["Re_Median"] > 0) &
    (df["Re_Median"] <= 1) &
    (df["Rct_Median"] > 0) &
    (df["Rct_Median"] <= 1)
].copy()

print("Valid Battery Cells:", len(df))

if len(df) < 10:
    raise ValueError(
        "Not enough valid battery cells for anomaly detection."
    )

# Step 5: Prepare input features
X = df[features]

# Step 6: Build Isolation Forest pipeline
mismatch_model = Pipeline([
    ("scaler", StandardScaler()),
    ("isolation_forest", IsolationForest(
        n_estimators=200,
        contamination=0.10,
        random_state=42
    ))
])

# Step 7: Train the model
mismatch_model.fit(X)

# Step 8: Predict anomalies
predictions = mismatch_model.predict(X)

anomaly_scores = -mismatch_model.decision_function(X)

# Step 9: Create results
results = df[["Cell_ID"]].copy()

results["Anomaly_Score"] = anomaly_scores

results["Mismatch_Status"] = np.where(
    predictions == -1,
    "POTENTIAL MISMATCH",
    "NORMAL PROFILE"
)

results = results.sort_values(
    "Anomaly_Score",
    ascending=False
).reset_index(drop=True)

# Step 10: Save results
results.to_csv(
    "battery_mismatch_detection_results.csv",
    index=False
)

joblib.dump(
    mismatch_model,
    "battery_mismatch_detection_model.pkl"
)

# Step 11: Display summary
print("\nMISMATCH DETECTION RESULTS")
print("--------------------------------------")

print(
    results["Mismatch_Status"].value_counts()
)

print("\nBattery-wise Results:")
print(results.to_string(index=False))

print("\nSaved Files:")
print("1. battery_mismatch_detection_results.csv")
print("2. battery_mismatch_detection_model.pkl")

print("\nMismatch Detection Model Completed!")

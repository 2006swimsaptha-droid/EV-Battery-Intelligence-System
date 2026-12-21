import pandas as pd
import numpy as np

df = pd.read_csv("battery_cycle_summary.csv")

print("========== IMPEDANCE DATA ANALYSIS ==========")

imp = df[df["Cycle_Type"] == "impedance"].copy()

for col in ["Re", "Rct"]:

    print(f"\n========== {col} ==========")

    values = pd.to_numeric(imp[col], errors="coerce")

    print("Total records:", len(values))
    print("Missing:", values.isna().sum())
    print("Zero values:", (values == 0).sum())
    print("Negative values:", (values < 0).sum())
    print("Infinite values:", np.isinf(values).sum())

    valid = values.replace([np.inf, -np.inf], np.nan).dropna()

    print("\nPercentiles:")
    print(valid.quantile([
        0,
        0.01,
        0.05,
        0.25,
        0.50,
        0.75,
        0.95,
        0.99,
        1
    ]))

    print("\nLargest 10 values:")
    print(valid.nlargest(10).to_list())

    print("\nSmallest 10 values:")
    print(valid.nsmallest(10).to_list())

print("\n========== COMPLETED ==========")
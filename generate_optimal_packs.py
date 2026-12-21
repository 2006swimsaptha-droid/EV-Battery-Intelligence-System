
from pathlib import Path
from itertools import combinations

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

SCORE_PATH = BASE_DIR / "battery_pairwise_compatibility_scores.csv"
PREDICTION_PATH = BASE_DIR / "battery_compatibility_predictions.csv"
OUTPUT_PATH = BASE_DIR / "optimal_battery_pack_combinations.csv"

for path in [SCORE_PATH, PREDICTION_PATH]:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path.name}")

scores = pd.read_csv(SCORE_PATH)
predictions = pd.read_csv(PREDICTION_PATH)

results = []

for group in sorted(predictions["Compatibility_Group"].unique()):

    cells = predictions.loc[
        predictions["Compatibility_Group"] == group,
        "Cell_ID"
    ].dropna().unique().tolist()

    if len(cells) < 4:
        continue

    group_scores = scores[
        scores["Compatibility_Group"] == group
    ]

    score_lookup = {}

    for _, row in group_scores.iterrows():
        pair = frozenset([row["Cell_A"], row["Cell_B"]])
        score_lookup[pair] = row["Compatibility_Score"]

    for pack in combinations(cells, 4):

        pair_scores = []

        for a, b in combinations(pack, 2):
            pair = frozenset([a, b])

            if pair not in score_lookup:
                break

            pair_scores.append(score_lookup[pair])

        if len(pair_scores) != 6:
            continue

        results.append({
            "Compatibility_Group": group,
            "Selected_Cells": ", ".join(pack),
            "Average_Compatibility": sum(pair_scores) / 6,
            "Minimum_Pair_Score": min(pair_scores)
        })

result_df = pd.DataFrame(results)

if result_df.empty:
    raise ValueError("No valid four-cell combinations were generated.")

result_df = result_df.sort_values(
    ["Minimum_Pair_Score", "Average_Compatibility"],
    ascending=False
)

result_df.to_csv(OUTPUT_PATH, index=False)

print("\n========== OPTIMAL BATTERY PACK RESULTS ==========")
print("Total combinations:", len(result_df))
print("\nTop 10 recommended combinations:")
print(result_df.head(10).to_string(index=False))
print("\nSaved:", OUTPUT_PATH.name)

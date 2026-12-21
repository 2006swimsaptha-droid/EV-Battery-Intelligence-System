
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Scripts executed in the correct dependency order
PIPELINE = [
    ("Preparing battery compatibility features",
     "prepare_compatibility_features.py"),

    ("Predicting battery compatibility groups",
     "predict_compatibility.py"),

    ("Calculating pairwise compatibility scores",
     "calculate_compatibility_scores.py"),

    ("Generating optimal battery pack combinations",
     "generate_optimal_packs.py"),

    ("Generating degradation risk predictions",
     "generate_degradation_risk.py"),

    ("Training battery mismatch detection model",
     "train_mismatch_detection.py"),

    ("Generating battery early warning report",
     "generate_early_warning.py"),
]

print("\n" + "=" * 60)
print("       EV BATTERY INTELLIGENCE SYSTEM")
print("          MASTER EXECUTION PIPELINE")
print("=" * 60)

for index, (description, script) in enumerate(PIPELINE, start=1):

    script_path = BASE_DIR / script

    print("\n" + "-" * 60)
    print(f"STEP {index}/{len(PIPELINE)}: {description}")
    print("-" * 60)

    if not script_path.exists():
        print(f"ERROR: Required script not found: {script}")
        sys.exit(1)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR
    )

    if result.returncode != 0:
        print(f"\nPIPELINE STOPPED!")
        print(f"Failed script: {script}")
        print("Correct the error before continuing.")
        sys.exit(result.returncode)

    print(f"\nSUCCESS: {script}")

print("\n" + "=" * 60)
print("       ALL PIPELINE STEPS COMPLETED!")
print("=" * 60)

# Verify important output files
outputs = [
    "battery_compatibility_features_raw.csv",
    "battery_compatibility_predictions.csv",
    "battery_pairwise_compatibility_scores.csv",
    "optimal_battery_pack_combinations.csv",
    "battery_degradation_risk_results.csv",
    "battery_mismatch_detection_results.csv",
    "battery_early_warning_report.csv",
]

print("\nGENERATED PROJECT FILES")
print("-" * 40)

for filename in outputs:
    path = BASE_DIR / filename

    if path.exists():
        print(f"[OK] {filename}")
    else:
        print(f"[MISSING] {filename}")

print("\nPROJECT PIPELINE FINISHED SUCCESSFULLY!")
print("\nTo launch the dashboard, run:")
print("streamlit run app.py")

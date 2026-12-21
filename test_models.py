from pathlib import Path

import joblib
import sklearn

print("Python environment: scikit-learn", sklearn.__version__)

project_root = Path(__file__).resolve().parent
files = [
    project_root / "battery_compatibility_model.pkl",
    project_root / "battery_compatibility_scaler.pkl",
    project_root / "battery_degradation_prediction_model.pkl",
]

for file in files:
    print("\nTesting:", file.name)

    try:
        model = joblib.load(file)
        print("Successfully loaded!")
        print("Model type:", type(model).__name__)

    except Exception as error:
        print("Failed:", repr(error))

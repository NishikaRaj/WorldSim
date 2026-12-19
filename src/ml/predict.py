
from pathlib import Path
import joblib
import pandas as pd

# ============================================================
# MODEL PATHS
# ============================================================

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"

DETECTION_MODEL_PATH = MODEL_DIR / "leak_detection_demand_aware.joblib"
LOCALISATION_MODEL_PATH = MODEL_DIR / "leak_localisation_demand_aware.joblib"

# ============================================================
# FEATURE DEFINITIONS
# ============================================================

FEATURES = [
    "pressure_J1_m",
    "pressure_J2_m",
    "pressure_J3_m",
    "pressure_J4_m",
    "flow_P1_Lps",
    "flow_P2_Lps",
    "flow_P3_Lps",
    "flow_P4_Lps",
    "flow_P5_Lps",
    "demand_multiplier_J1",
    "demand_multiplier_J2",
    "demand_multiplier_J3",
    "demand_multiplier_J4"
]

# ============================================================
# LOAD MODELS
# ============================================================

detection_model = joblib.load(DETECTION_MODEL_PATH)
localisation_model = joblib.load(LOCALISATION_MODEL_PATH)


# ============================================================
# PREDICTION FUNCTION
# ============================================================

def predict_leak(sensor_data):

    """
    Predict whether a leak exists and, if detected,
    identify its likely junction.

    sensor_data must contain all 13 model features.
    """

    # Convert input into DataFrame
    input_df = pd.DataFrame([sensor_data])

    # Validate features
    missing = [feature for feature in FEATURES
               if feature not in input_df.columns]

    if missing:
        raise ValueError(f"Missing features: {missing}")

    input_df = input_df[FEATURES]

    # --------------------------------------------------------
    # LEAK DETECTION
    # --------------------------------------------------------

    detection_prediction = detection_model.predict(input_df)[0]

    detection_probabilities = detection_model.predict_proba(input_df)[0]

    detection_classes = list(detection_model.classes_)

    leak_index = detection_classes.index("leak")
    leak_probability = float(detection_probabilities[leak_index])

    result = {
        "status": detection_prediction,
        "leak_probability": leak_probability,
        "location": None,
        "location_probabilities": None
    }

    # --------------------------------------------------------
    # LEAK LOCALISATION
    # --------------------------------------------------------

    if detection_prediction == "leak":

        location_prediction = localisation_model.predict(input_df)[0]

        location_probabilities = localisation_model.predict_proba(input_df)[0]

        location_classes = list(localisation_model.classes_)

        result["location"] = location_prediction

        result["location_probabilities"] = {
            location_classes[i]: float(location_probabilities[i])
            for i in range(len(location_classes))
        }

    return result

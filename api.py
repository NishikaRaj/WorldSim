
from pathlib import Path
import json

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.ml.predict import predict_leak, FEATURES


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT = Path(__file__).resolve().parent

SCENARIO_FILE = ROOT / "outputs" / "randomized_scenario_dataset.csv"
FORECAST_FILE = ROOT / "outputs" / "forecasting" / "forecast_hydraulic_results.csv"


# ============================================================
# 2. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="WorldSim Nexus API",
    description="Backend API for the WorldSim digital twin dashboard.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)



# ============================================================
# 3. DATA HELPERS
# ============================================================

def load_scenarios():
    if not SCENARIO_FILE.exists():
        raise HTTPException(
            status_code=500,
            detail="Scenario dataset was not found."
        )

    return pd.read_csv(SCENARIO_FILE)


def load_forecast():
    if not FORECAST_FILE.exists():
        raise HTTPException(
            status_code=500,
            detail="Hydraulic forecast file was not found."
        )

    return pd.read_csv(FORECAST_FILE)


def dataframe_records(df):
    """Convert a DataFrame into JSON-safe records."""
    return json.loads(df.to_json(orient="records"))


# ============================================================
# 4. HEALTH CHECK
# ============================================================

@app.get("/health")
def health_check():
    return {
        "status": "online",
        "project": "WorldSim Nexus",
        "backend": "FastAPI",
        "ml_models": "loaded"
    }


# ============================================================
# 5. DASHBOARD DATA
# ============================================================

@app.get("/dashboard")
def dashboard_data():

    df = load_scenarios()

    total = len(df)
    leak_count = int((df["label"] == "leak").sum())
    healthy_count = int((df["label"] == "healthy").sum())

    leaks = df[df["label"] == "leak"]

    location_counts = (
        leaks["leak_location"]
        .value_counts()
        .to_dict()
    )

    severity_counts = (
        leaks["leak_severity"]
        .value_counts()
        .to_dict()
    )

    pressure_columns = [
        "pressure_J1_m",
        "pressure_J2_m",
        "pressure_J3_m",
        "pressure_J4_m"
    ]

    average_pressures = {
        column.replace("pressure_", "").replace("_m", ""):
        round(float(df[column].mean()), 3)
        for column in pressure_columns
    }

    return {
        "summary": {
            "total_scenarios": total,
            "leak_scenarios": leak_count,
            "healthy_scenarios": healthy_count,
            "leak_rate_percent": round(
                (leak_count / total) * 100, 2
            ) if total else 0,
            "average_leak_flow_lps": round(
                float(leaks["leak_flow_Lps"].mean()), 3
            ) if not leaks.empty else 0,
            "average_pressure_m": round(
                float(df[pressure_columns].mean().mean()), 3
            )
        },
        "location_distribution": location_counts,
        "severity_distribution": severity_counts,
        "average_pressures": average_pressures,
        "recent_scenarios": dataframe_records(
            df.tail(12).iloc[::-1]
        )
    }


# ============================================================
# 6. HYDRAULIC FORECAST
# ============================================================

@app.get("/forecast")
def forecast_data():

    df = load_forecast()

    result = pd.DataFrame()

    result["timestamp"] = df["timestamp"]
    result["predicted_demand_lps"] = (
        df["predicted_total_demand_m3s"] * 1000
    )
    result["demand_multiplier"] = df["demand_multiplier"]

    for junction in ["J1", "J2", "J3", "J4"]:
        result[f"pressure_{junction}_m"] = df[
            f"pressure_{junction}_m"
        ]

    for pipe in ["P1", "P2", "P3", "P4", "P5"]:
        result[f"flow_{pipe}_lps"] = (
            df[f"flow_{pipe}_m3s"] * 1000
        )

    return {
        "forecast_hours": len(result),
        "unit_demand": "L/s",
        "unit_pressure": "m",
        "unit_flow": "L/s",
        "data": dataframe_records(result)
    }


# ============================================================
# 7. SCENARIO EXPLORER
# ============================================================

@app.get("/scenarios")
def scenario_data(limit: int = 100):

    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 500."
        )

    df = load_scenarios()

    return {
        "total": len(df),
        "returned": min(limit, len(df)),
        "data": dataframe_records(df.head(limit))
    }


# ============================================================
# 8. ML PREDICTION INPUT
# ============================================================

class SensorInput(BaseModel):

    pressure_J1_m: float
    pressure_J2_m: float
    pressure_J3_m: float
    pressure_J4_m: float

    flow_P1_Lps: float
    flow_P2_Lps: float
    flow_P3_Lps: float
    flow_P4_Lps: float
    flow_P5_Lps: float

    demand_multiplier_J1: float
    demand_multiplier_J2: float
    demand_multiplier_J3: float
    demand_multiplier_J4: float


# ============================================================
# 9. ML LEAK DETECTION + LOCALISATION
# ============================================================

@app.post("/predict")
def predict_sensor_data(sensor_data: SensorInput):

    try:
        input_data = sensor_data.model_dump()

        # Keep the exact feature order expected by the models.
        input_data = {
            feature: input_data[feature]
            for feature in FEATURES
        }

        prediction = predict_leak(input_data)

        return {
            "success": True,
            "prediction": prediction
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


from src.ml.predict import predict_leak

# Example sensor readings
sample = {
    "pressure_J1_m": 89.0,
    "pressure_J2_m": 87.0,
    "pressure_J3_m": 82.0,
    "pressure_J4_m": 88.0,

    "flow_P1_Lps": 18.9,
    "flow_P2_Lps": 6.6,
    "flow_P3_Lps": 7.2,
    "flow_P4_Lps": 2.6,
    "flow_P5_Lps": 0.4,

    "demand_multiplier_J1": 1.0,
    "demand_multiplier_J2": 1.0,
    "demand_multiplier_J3": 1.0,
    "demand_multiplier_J4": 1.0
}

result = predict_leak(sample)

print("\n========== WORLDSIM ML PREDICTION ==========")

print("Network status:", result["status"])
print("Leak probability:", round(result["leak_probability"] * 100, 2), "%")

if result["location"]:
    print("Predicted leak location:", result["location"])
    print("Location probabilities:")

    for location, probability in result["location_probabilities"].items():
        print(location, ":", round(probability * 100, 2), "%")

print("\n============================================")

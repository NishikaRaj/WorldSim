
# WorldSim — System Architecture

## 1. Architecture Overview

WorldSim follows a modular architecture consisting of five major layers.

## 2. Layer 1 — Water Network Model

Represents the physical structure of the distribution network.

Components:
- Reservoirs
- Junctions
- Pipelines
- Pumps
- Valves
- Storage tanks

Technology: WNTR and EPANET.

## 3. Layer 2 — Hydraulic Simulation Engine

Simulates the physical behaviour of water throughout the network.

Outputs:
- Junction pressure
- Pipeline flow
- Water demand
- Reservoir levels
- Hydraulic head

Technology: EPANET through WNTR.

## 4. Layer 3 — Machine Learning Engine

Uses simulation-generated data to learn patterns associated with network behaviour.

Modules:
- Leakage detection
- Pressure anomaly detection
- Water demand forecasting

Technology: Python, Pandas and Scikit-learn.

## 5. Layer 4 — Scenario and Optimization Engine

Allows users to modify network conditions and compare possible interventions.

Example scenarios:
- Pipeline leakage
- Pump failure
- Increased demand
- Reduced supply
- Valve adjustments

The optimization module will compare operating strategies using measurable network performance indicators.

## 6. Layer 5 — Visualization Interface

Provides an interactive interface for exploring the digital twin.

Features:
- Network visualization
- Pressure distribution
- Flow analysis
- Leakage alerts
- Demand forecasts
- Scenario comparisons

Technology: Streamlit and Plotly.

## 7. Data Flow

Network Configuration
        |
        v
Hydraulic Simulation
        |
        v
Simulation Dataset
        |
        v
Machine Learning Models
        |
        v
Scenario Analysis and Optimization
        |
        v
Interactive Dashboard

## 8. Validation

Each module will be tested independently before integration.

Predictions will be compared with held-out simulated scenarios, and optimization results will be checked against the original hydraulic baseline.

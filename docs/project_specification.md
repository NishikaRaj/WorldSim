
# WorldSim
## AI-Powered Urban Water Distribution Digital Twin

### 1. Project Overview

WorldSim is an AI-powered digital twin prototype designed to simulate an urban water distribution network.

It combines hydraulic simulation, machine learning and optimization techniques to study network behaviour, identify potential leakage and evaluate strategies for improving water distribution efficiency.

The project will use a representative Indian urban water network as its case study.

### 2. Problem Statement

Urban water distribution systems face challenges such as pipeline leakage, pressure fluctuations, changing water demand and inefficient resource distribution.

These problems can result in significant water losses and unreliable supply.

WorldSim aims to develop a simulation-based intelligent system that can model these problems, analyse their effects and evaluate possible solutions before they are implemented in a real network.

### 3. Project Objectives

1. Develop a representative urban water distribution network.
2. Simulate normal hydraulic behaviour.
3. Introduce controlled leakage and failure scenarios.
4. Generate datasets from hydraulic simulations.
5. Develop machine learning models for leakage detection.
6. Forecast water demand and pressure variations.
7. Evaluate different operational interventions.
8. Build an interactive digital twin dashboard.

### 4. Core Parameters

- Water pressure at network junctions.
- Water flow through pipelines.
- Water demand at individual junctions.
- Estimated leakage volume.
- Reservoir water levels.
- Water supplied versus water demanded.
- Network performance under different scenarios.

### 5. Technical Approach

**Hydraulic Simulation**
- EPANET
- WNTR
- Extended-period hydraulic simulation

**Machine Learning**
- Scikit-learn
- Random Forest
- Gradient Boosting
- Anomaly detection
- Time-series forecasting

**Network Analysis**
- NetworkX
- Graph-based network representation

**Visualization and Application**
- Streamlit
- Plotly
- Matplotlib

### 6. Main Functionalities

**A. Network Simulation**

Create a virtual water distribution network consisting of reservoirs, junctions, pipes, pumps and valves.

**B. Leakage Simulation**

Introduce controlled leakage scenarios and study their effects on network pressure and flow.

**C. AI-Based Leakage Detection**

Train machine learning models to identify abnormal network behaviour and classify potential leakage scenarios.

**D. Demand Forecasting**

Predict changing water demand across different network zones.

**E. Scenario Analysis**

Simulate different operating conditions, including increased demand, pipe leakage and pump failure.

**F. Optimization**

Compare possible operational interventions to reduce water loss while maintaining adequate supply.

### 7. Evaluation Strategy

The project will be evaluated using:

- Precision, recall and F1-score for leak detection.
- False alarm rate.
- Forecasting MAE and RMSE.
- Water loss before and after interventions.
- Pressure and supply performance.
- Comparison against baseline methods.

Training and testing scenarios will be separated to avoid data leakage.

### 8. Project Limitations

WorldSim is initially a simulation-based prototype.

Its network and measurements will be generated using hydraulic simulation rather than direct access to a municipal water network.

Its predictions and recommendations will require real-world validation before operational deployment.

### 9. Expected Outcome

A reproducible prototype that demonstrates how hydraulic simulation and machine learning can work together to support urban water distribution management.

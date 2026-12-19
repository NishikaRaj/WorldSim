# WorldSim — AI-Powered Water Distribution Digital Twin

**WorldSim** is an AI/ML-powered digital twin project that simulates and analyses a water distribution network. It combines hydraulic modelling, demand forecasting, machine learning, and interactive visualisation to explore how a real-world water network behaves under different operating conditions.

The project includes **WorldSim Nexus**, an interactive Streamlit dashboard for exploring network behaviour, simulating leak scenarios, and analysing predictions.

## Key Features

- **Hydraulic Simulation:** Models a water distribution network using WNTR and EPANET.
- **Demand Forecasting:** Forecasts future water demand and studies its impact on network conditions.
- **Leak Detection:** Uses machine learning to distinguish between healthy and leakage scenarios.
- **Leak Localisation:** Analyses sensor patterns to identify the likely location of a simulated leak.
- **Scenario Simulation:** Allows different demand and leakage conditions to be explored.
- **3D Network Visualisation:** Displays the network, junctions, pipes, pressure conditions, and flow behaviour.
- **Performance Analysis:** Includes model evaluation, validation, and generalisation experiments.

## Tech Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Hydraulic Modelling | WNTR, EPANET |
| Data Processing | NumPy, Pandas |
| Machine Learning | Scikit-learn |
| Visualisation | Plotly, Matplotlib |
| Dashboard | Streamlit |

## Project Structure

```text
WorldSim/
├── app.py
├── requirements.txt
├── data/
├── docs/
├── models/
├── outputs/
│   └── forecasting/
└── src/
    ├── forecasting/
    ├── ml/
    └── simulation/
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/NishikaRaj/WorldSim.git
cd WorldSim
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows**
```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the dashboard

```bash
streamlit run app.py
```

## Project Validation

WorldSim includes simulation and dataset validation experiments.

- Randomised scenario dataset containing 500 simulated scenarios.
- Global mass-balance validation passed for all 500 scenarios.
- Junction-level mass-balance validation passed for all 2,000 checks.
- Experiments investigating leak detection, localisation, and unseen-demand generalisation.

## Important Note

The current network and datasets are simulation-based. Machine learning results demonstrate performance within the simulated environment and should not be interpreted as validated performance on real municipal water distribution systems.

## Future Work

- Improve model generalisation under unseen operating conditions.
- Integrate live machine-learning predictions into the dashboard.
- Explore real-world water network datasets.
- Improve forecasting and leak detection reliability.
- Extend the digital twin to more complex network configurations.

---

**WorldSim Nexus** — Exploring intelligent simulation for smarter water distribution systems.
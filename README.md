# WorldSim Nexus
### AI-Powered Digital Twin for Intelligent Water Distribution

WorldSim is a simulation-based digital twin prototype that combines hydraulic modelling, machine learning, demand forecasting, and interactive 3D visualisation to analyse the behaviour of an urban water distribution network.

**WorldSim Nexus** is its interactive command centre, providing a unified interface to explore network conditions, inspect simulated scenarios, forecast demand, and detect and localise potential pipeline leaks.
---


## Dashboard Preview

### WorldSim Nexus Command Centre

![WorldSim Dashboard](docs/screenshots/dashboard.png)
![WorldSim Nexus Command Centre](docs/screenshots/dashboard1.png)

*The WorldSim Nexus Command Centre — real-time dashboard interface for exploring simulated network pressure, demand, pipe flow and leak scenarios.*

### 3D Network Explorer

![3D Network Explorer](docs/screenshots/network-explorer.png)

*Interactive 3D city environment with buildings, pipelines, reservoir and junctions.*

### AI/ML Analytics — Demand Intelligence

![Demand Intelligence](docs/screenshots/ml-analytics1.png)

*Water demand analysis and forecasting.*

### AI/ML Analytics — Leak Detection

![Leak Detection](docs/screenshots/ml-analytics2.png)

*Machine-learning-powered leak detection and analysis.*


## Overview

Urban water distribution networks face challenges such as pipeline leakage, fluctuating demand, pressure variations, and inefficient resource distribution.

WorldSim addresses these challenges through a virtual water network where operating conditions can be simulated, analysed, and evaluated without directly affecting physical infrastructure.

The system combines:

- Hydraulic simulation using WNTR and EPANET.
- Machine learning for leak detection and localisation.
- Water demand forecasting.
- A FastAPI backend for model inference and data access.
- An interactive Next.js dashboard with 3D network visualisation.

## Key Features

### 1. Hydraulic Digital Twin
- Builds a representative water distribution network.
- Simulates pressure, flow, and demand conditions.
- Models controlled pipeline leakage scenarios.
- Validates hydraulic mass balance.

### 2. AI-Based Leak Detection
- Uses a demand-aware machine learning model.
- Analyses pressure, flow, and demand measurements.
- Estimates the likelihood of a leakage scenario.
- Supports predictions through the FastAPI backend.

### 3. Leak Localisation
- Identifies the most likely junction associated with a simulated leak.
- Provides junction-level prediction probabilities.
- Uses a separate trained machine learning model.

### 4. Demand Forecasting
- Uses a trained forecasting model to predict water demand.
- Evaluates forecasting performance using MAE and RMSE.
- Includes saved hydraulic forecast outputs for dashboard analysis.

### 5. Scenario Analysis
- Generates healthy and leakage scenarios.
- Examines different leak locations and severity levels.
- Supports inspection and comparison of simulated scenarios.

### 6. WorldSim Nexus Dashboard
- Interactive command centre.
- Demand intelligence and forecasting views.
- Leak detection and localisation interfaces.
- Scenario investigation tools.
- 3D visualisation of a representative network environment.

---

## Technology Stack

| Component | Technologies |
|---|---|
| Programming | Python, TypeScript |
| Hydraulic Simulation | WNTR, EPANET |
| Machine Learning | Scikit-learn |
| Data Processing | NumPy, Pandas |
| Backend API | FastAPI, Uvicorn |
| Frontend | Next.js, React |
| 3D Visualisation | Three.js, React Three Fiber |
| Charts | Recharts, Plotly |
| Styling | Tailwind CSS |
| Legacy Dashboard | Streamlit |

---

## System Architecture

WorldSim follows a modular architecture connecting hydraulic simulation, machine learning, backend services, and the frontend dashboard.

```text
             WATER NETWORK MODEL
                      |
                      v
             HYDRAULIC SIMULATION
                WNTR / EPANET
                      |
                      v
              SIMULATION DATASETS
                      |
          +-----------+-----------+
          |                       |
          v                       v
    LEAK DETECTION          DEMAND FORECASTING
          |                       |
          v                       v
    LEAK LOCALISATION       FORECAST RESULTS
          |                       |
          +-----------+-----------+
                      |
                      v
               FASTAPI BACKEND
                      |
                      v
             NEXT.JS FRONTEND
                      |
                      v
              WORLDSIM NEXUS
```

### Application Architecture

- **Simulation layer:** Generates hydraulic measurements and simulated operating scenarios.
- **ML layer:** Performs leak detection, localisation, and demand forecasting.
- **API layer:** Exposes dashboard data, forecasts, scenarios, and prediction endpoints.
- **Frontend layer:** Presents information through an interactive dashboard.

---

## Machine Learning Performance

WorldSim uses simulation-generated datasets to train and evaluate its machine learning models.

### Leak Detection

| Metric | Result |
|---|---:|
| Evaluation method | Cross-validation |
| Training scenarios | 500 |
| Healthy scenarios | 100 |
| Leak scenarios | 400 |
| Balanced accuracy | 92.25% |

### Leak Localisation

| Metric | Result |
|---|---:|
| Evaluation method | Cross-validation |
| Leak scenarios | 400 |
| Accuracy | 99.75% |
| Balanced accuracy | 99.75% |
| Macro F1-score | 99.75% |

### Demand Forecasting

The forecasting model was evaluated using recursive forecasting experiments.

| Metric | Result |
|---|---:|
| MAE | 0.000197 m³/s |
| RMSE | 0.000251 m³/s |

**Important:** These results are based on synthetic hydraulic simulation data and the project's evaluation setup. They do not represent validated performance on real municipal water distribution networks.

---

## Hydraulic Validation

The project includes automated hydraulic consistency checks.

| Validation | Result |
|---|---:|
| Simulated scenarios | 500 |
| Global mass-balance checks passed | 500 / 500 |
| Junction-level checks passed | 2,000 / 2,000 |

These checks help verify the consistency of the generated simulation data.

---

## Project Structure

```text
WorldSim/
│
├── api.py
├── app.py
├── requirements.txt
│
├── frontend/
│   ├── app/
│   ├── components/
│   │   ├── nexus/
│   │   └── ui/
│   ├── lib/
│   ├── public/
│   └── package.json
│
├── src/
│   ├── simulation/
│   ├── ml/
│   └── forecasting/
│
├── models/
│   ├── demand_forecasting_model.joblib
│   ├── leak_detection_demand_aware.joblib
│   └── leak_localisation_demand_aware.joblib
│
├── outputs/
│   ├── forecasting/
│   ├── figures/
│   ├── randomized_scenario_dataset.csv
│   └── ml_dataset.csv
│
├── docs/
│   ├── learning_notes.md
│   ├── project_specification.md
│   └── system_architecture.md
│
└── README.md
```

---

## Getting Started

### Prerequisites

Install the following before running the project:

- Python 3.13
- Node.js
- pnpm

### 1. Clone the repository

```bash
git clone https://github.com/NishikaRaj/WorldSim.git
cd WorldSim
```

### 2. Set up the Python environment

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it.

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the FastAPI backend

From the root `WorldSim` directory:

```bash
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Set up the frontend

Open a second terminal:

```bash
cd WorldSim/frontend
```

Install dependencies:

```bash
pnpm install
```

Start the development server:

```bash
pnpm dev
```

Open the application:

```text
http://localhost:3000
```

The frontend uses `http://127.0.0.1:8000` as its default backend URL.

To configure a different backend URL, create `frontend/.env.local`:

```env
NEXT_PUBLIC_WORLDSIM_API_URL=http://127.0.0.1:8000
```

### Optional: Run the Streamlit dashboard

The original Python dashboard is also available:

```bash
streamlit run app.py
```

---

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /health` | Backend health status |
| `GET /dashboard` | Dashboard summary and scenario statistics |
| `GET /forecast` | Saved demand and hydraulic forecast results |
| `GET /scenarios` | Retrieve simulated scenarios |
| `POST /predict` | Perform leak detection and localisation |

---

## Limitations

- The current network is a representative simulated water distribution system.
- Training and evaluation datasets are generated through hydraulic simulation.
- ML performance has not been validated on real municipal sensor measurements.
- The 3D city environment is an illustrative visualisation, not a geographically accurate reconstruction of the hydraulic network.
- Some dashboard operational states are local interface states rather than persistent real-world control actions.
- Saved forecast results are not equivalent to a live forecast from real-time sensor data.

---

## Future Improvements

- Expand the hydraulic network to represent more complex distribution systems.
- Integrate real-world water network datasets.
- Improve model generalisation under unseen operating conditions.
- Introduce live sensor-data integration.
- Develop persistent incident monitoring and operational workflows.
- Explore optimisation of water distribution and leak-response strategies.

---

## Author

**Nishika Raj**

Robotics and Artificial Intelligence Student

GitHub: [NishikaRaj](https://github.com/NishikaRaj)

---

*WorldSim Nexus — Simulating today, understanding tomorrow's water networks.*
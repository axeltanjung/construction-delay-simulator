# Construction Delay Risk Simulator

A production-ready, ML-powered web application that helps construction project managers predict delays, identify bottlenecks, simulate scenarios, and optimize resource allocation.

![Stack](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square)
![Stack](https://img.shields.io/badge/Frontend-React+Vite-61DAFB?style=flat-square)
![Stack](https://img.shields.io/badge/ML-LightGBM+SHAP-FF6F00?style=flat-square)
![Stack](https://img.shields.io/badge/Deploy-Docker-2496ED?style=flat-square)

---

## Overview

This system combines **Machine Learning**, **Monte Carlo Simulation**, **Causal Inference**, and **Optimization** to answer:

- What is the probability my project will be delayed?
- Which tasks are the bottlenecks?
- What intervention minimizes delay AND cost?
- What happens if I change resources or schedule?

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (React)                  │
│  Dashboard │ Task Graph │ Simulation │ Risk Analysis │
│  Scenario Simulator │ Optimization Panel            │
└──────────────────────┬──────────────────────────────┘
                       │ REST API
┌──────────────────────┴──────────────────────────────┐
│                  Backend (FastAPI)                    │
│                                                      │
│  ┌──────────────┐  ┌───────────────┐  ┌───────────┐ │
│  │ Graph Engine  │  │ ML Predictor  │  │ Monte     │ │
│  │ (NetworkX)    │  │ (GBM + SHAP)  │  │ Carlo Sim │ │
│  └──────────────┘  └───────────────┘  └───────────┘ │
│  ┌──────────────┐  ┌───────────────┐                 │
│  │ Causal       │  │ Optimizer     │                 │
│  │ Inference    │  │ (Resource)    │                 │
│  └──────────────┘  └───────────────┘                 │
│  ┌──────────────────────────────────┐                │
│  │ Data Generator (Synthetic Data)  │                │
│  └──────────────────────────────────┘                │
└──────────────────────────────────────────────────────┘
```

---

## Features

### Dashboard
- **Project Overview** — total tasks, risk level, estimated completion (P50/P90/P95)
- **Bottleneck Detection** — top 5 bottleneck tasks ranked by composite score
- **Completion Distribution** — Monte Carlo histogram with percentile markers

### Task Dependency Graph
- Interactive SVG DAG visualization
- Critical path highlighting (blue)
- Node details: duration, slack, complexity

### Risk Analysis
- Top 5 risky tasks by delay probability
- SHAP-based feature importance chart
- Risk level badges (low / medium / high)

### Scenario Simulator
- Adjust worker allocation per task via sliders
- Weather mitigation slider (0–100%)
- Live re-simulation with comparison to baseline
- Cost impact in Rupiah

### Optimization Engine
- Set budget (Rupiah), click "Find Optimal Strategy"
- Greedy cost-efficiency optimization
- Recommended actions with cost/delay tradeoff
- Cost vs Delay tradeoff chart

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS, Recharts, Framer Motion, Lucide Icons |
| Backend | FastAPI, Python 3.11 |
| ML | scikit-learn (GradientBoosting), SHAP |
| Graph | NetworkX (DAG, Critical Path Method) |
| Simulation | NumPy (Monte Carlo, 1000+ runs) |
| Causal | Counterfactual simulation (worker/weather interventions) |
| Deploy | Docker, Docker Compose, Nginx |

---

## Project Structure

```
construction-delay-simulator/
├── backend/
│   ├── main.py                 # FastAPI app (12 endpoints)
│   ├── data_generator.py       # Synthetic dataset (20 tasks, weather, supply)
│   ├── graph_engine.py         # DAG, CPM, bottleneck detection
│   ├── ml_predictor.py         # GBM classifier/regressor for delay
│   ├── simulation.py           # Monte Carlo simulation engine
│   ├── causal_inference.py     # Counterfactual impact estimation
│   ├── optimizer.py            # Resource allocation optimization
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main 6-tab dashboard layout
│   │   ├── api.js              # API client
│   │   ├── main.jsx            # Entry point
│   │   ├── index.css           # Tailwind + custom styles
│   │   └── components/
│   │       ├── ui.jsx              # Card, MetricCard, Badge, Button, etc.
│   │       ├── DAGVisualization.jsx # SVG task dependency graph
│   │       ├── SimulationChart.jsx  # Monte Carlo histogram
│   │       ├── RiskPanel.jsx        # Risk table + feature importance
│   │       ├── ScenarioSimulator.jsx # Interactive scenario controls
│   │       └── OptimizationPanel.jsx # Budget optimizer + tradeoff chart
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── nginx.conf
└── .gitignore
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/project/overview` | Project summary, risk level, P50/P90/P95 |
| GET | `/api/project/tasks` | All tasks with delay predictions |
| GET | `/api/graph` | DAG nodes and edges |
| GET | `/api/graph/bottlenecks` | Top 5 bottleneck tasks |
| GET | `/api/predictions` | ML delay predictions + feature importance |
| GET | `/api/simulation` | Baseline Monte Carlo results |
| POST | `/api/simulation/scenario` | Run custom scenario simulation |
| POST | `/api/causal/worker-impact` | Estimate impact of adding workers |
| GET | `/api/causal/weather-impact` | Estimate weather mitigation impact |
| POST | `/api/optimize` | Run resource optimization |
| POST | `/api/reset` | Reset and regenerate data |

---

## Quick Start

### Docker (Recommended)

```bash
cd construction-delay-simulator
docker-compose build --no-cache
docker-compose up
```

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001
- **API Docs**: http://localhost:8001/docs

### Local Development

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## Synthetic Dataset

The system generates a realistic 20-task construction project:

- **Tasks**: Site clearing → Foundation → Structure → MEP → Finishing → Handover
- **Dependencies**: Logical DAG (no cycles)
- **Complexity**: low / medium / high
- **Weather**: Seasonal rain patterns (wet/dry), affects outdoor tasks
- **Supply**: Random supply chain disruptions
- **Resources**: 50 workers, 7 equipment types
- **Costs**: Worker rates Rp 150,000 – 500,000/day (Indonesian Rupiah)

---

## Deployment (VPS / DigitalOcean)

1. SSH into your server
2. Install Docker and Docker Compose
3. Clone or copy the project
4. Run:

```bash
docker-compose build --no-cache
docker-compose up -d
```

5. (Optional) Set up a reverse proxy (Caddy/Nginx) for HTTPS:

```
# Caddyfile example
yourdomain.com {
    reverse_proxy localhost:3000
}
```

---

## Configuration

| Variable | Location | Default |
|----------|----------|---------|
| Backend port | `Dockerfile.backend`, `docker-compose.yml` | 8001 |
| Frontend port | `docker-compose.yml` | 3000 |
| Simulation runs | API request body | 1000 |
| Optimization budget | API request body | Rp 500,000,000 |
| Random seed | `data_generator.py` | 42 |

---

## License

MIT

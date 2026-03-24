from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import time

from data_generator import generate_all_data
from graph_engine import GraphEngine
from ml_predictor import DelayPredictor
from simulation import MonteCarloSimulator
from causal_inference import CausalInferenceEngine
from optimizer import ResourceOptimizer

app = FastAPI(
    title="Construction Delay Risk Simulator",
    description="ML-powered construction project delay prediction and optimization",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_DATA = None
GRAPH_ENGINE = None
ML_PREDICTOR = None


def get_data():
    global PROJECT_DATA, GRAPH_ENGINE, ML_PREDICTOR
    if PROJECT_DATA is None:
        PROJECT_DATA = generate_all_data(seed=42)
        GRAPH_ENGINE = GraphEngine(PROJECT_DATA["tasks"])
        ML_PREDICTOR = DelayPredictor()
        ML_PREDICTOR.train(
            PROJECT_DATA["tasks"],
            PROJECT_DATA["weather"],
            PROJECT_DATA["supply"],
        )
    return PROJECT_DATA, GRAPH_ENGINE, ML_PREDICTOR


class ScenarioRequest(BaseModel):
    worker_overrides: Optional[Dict[str, int]] = Field(default=None)
    weather_reduction: Optional[float] = Field(default=0.0, ge=0.0, le=1.0)
    n_runs: Optional[int] = Field(default=1000, ge=100, le=5000)


class OptimizationRequest(BaseModel):
    budget_rupiah: Optional[float] = Field(default=500_000_000)
    max_extra_workers: Optional[int] = Field(default=8, ge=1, le=20)
    n_runs: Optional[int] = Field(default=300, ge=100, le=2000)


class CausalRequest(BaseModel):
    task_id: str
    additional_workers: int = Field(ge=1, le=20)
    n_runs: Optional[int] = Field(default=500, ge=100, le=2000)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "timestamp": time.time()}


@app.get("/api/project/overview")
def get_project_overview():
    data, engine, predictor = get_data()
    cpm = engine.compute_critical_path()
    predictions = predictor.predict(data["tasks"], data["weather"], data["supply"])
    avg_delay_prob = sum(p["delay_probability"] for p in predictions) / len(predictions)
    high_risk_count = sum(1 for p in predictions if p["risk_level"] == "high")
    if avg_delay_prob > 0.6:
        risk_level = "high"
    elif avg_delay_prob > 0.35:
        risk_level = "medium"
    else:
        risk_level = "low"

    sim = MonteCarloSimulator(data["tasks"], data["weather"], data["supply"])
    sim_result = sim.run_simulation(n_runs=500, seed=42)

    return {
        "total_tasks": len(data["tasks"]),
        "critical_path_length": len(cpm["critical_path"]),
        "planned_duration": cpm["project_duration"],
        "risk_level": risk_level,
        "avg_delay_probability": round(avg_delay_prob, 3),
        "high_risk_tasks": high_risk_count,
        "estimated_completion_p50": sim_result["p50"],
        "estimated_completion_p90": sim_result["p90"],
        "estimated_completion_p95": sim_result["p95"],
        "resources": data["resources"],
    }


@app.get("/api/project/tasks")
def get_tasks():
    data, _, predictor = get_data()
    predictions = predictor.predict(data["tasks"], data["weather"], data["supply"])
    pred_map = {p["task_id"]: p for p in predictions}
    result = []
    for t in data["tasks"]:
        merged = {**t, **pred_map.get(t["task_id"], {})}
        result.append(merged)
    return result


@app.get("/api/graph")
def get_graph():
    _, engine, _ = get_data()
    return engine.get_graph_data()


@app.get("/api/graph/bottlenecks")
def get_bottlenecks():
    _, engine, _ = get_data()
    return engine.identify_bottlenecks(top_n=5)


@app.get("/api/predictions")
def get_predictions():
    data, _, predictor = get_data()
    predictions = predictor.predict(data["tasks"], data["weather"], data["supply"])
    feature_importance = predictor.get_feature_importance()
    return {"predictions": predictions, "feature_importance": feature_importance}


@app.get("/api/simulation")
def get_baseline_simulation():
    data, _, _ = get_data()
    sim = MonteCarloSimulator(data["tasks"], data["weather"], data["supply"])
    result = sim.run_simulation(n_runs=1000, seed=42)
    del result["completion_times"]
    return result


@app.post("/api/simulation/scenario")
def run_scenario(request: ScenarioRequest):
    data, _, predictor = get_data()
    sim = MonteCarloSimulator(data["tasks"], data["weather"], data["supply"])
    result = sim.run_simulation(
        n_runs=request.n_runs or 1000,
        worker_overrides=request.worker_overrides,
        weather_factor=1.0 - (request.weather_reduction or 0.0),
        seed=42,
    )

    baseline = sim.run_simulation(n_runs=request.n_runs or 1000, seed=42)

    total_extra_cost = 0
    if request.worker_overrides:
        task_map = {t["task_id"]: t for t in data["tasks"]}
        cost_rates = {"low": 150000, "medium": 250000, "high": 400000}
        for tid, new_workers in request.worker_overrides.items():
            if tid in task_map:
                task = task_map[tid]
                extra = max(0, new_workers - task["required_workers"])
                rate = cost_rates.get(task["task_complexity"], 250000)
                dur = result["task_stats"][tid]["mean"]
                total_extra_cost += extra * rate * dur

    predictions = predictor.predict(
        data["tasks"], data["weather"], data["supply"],
        worker_overrides=request.worker_overrides,
        weather_reduction=request.weather_reduction or 0.0,
    )

    del result["completion_times"]
    del baseline["completion_times"]

    return {
        "scenario_result": result,
        "baseline_result": {
            "mean_completion": baseline["mean_completion"],
            "p50": baseline["p50"],
            "p90": baseline["p90"],
            "p95": baseline["p95"],
        },
        "comparison": {
            "mean_change": round(result["mean_completion"] - baseline["mean_completion"], 1),
            "p90_change": round(result["p90"] - baseline["p90"], 1),
            "additional_cost_rupiah": round(total_extra_cost),
            "additional_cost_formatted": f"Rp {total_extra_cost:,.0f}",
        },
        "updated_predictions": predictions,
    }


@app.post("/api/causal/worker-impact")
def get_worker_impact(request: CausalRequest):
    data, _, _ = get_data()
    engine = CausalInferenceEngine(data["tasks"], data["weather"], data["supply"])
    return engine.estimate_worker_impact(
        request.task_id, request.additional_workers, n_runs=request.n_runs or 500
    )


@app.get("/api/causal/weather-impact")
def get_weather_impact(reduction: float = 0.5):
    data, _, _ = get_data()
    engine = CausalInferenceEngine(data["tasks"], data["weather"], data["supply"])
    return engine.estimate_weather_mitigation_impact(reduction)


@app.post("/api/optimize")
def run_optimization(request: OptimizationRequest):
    data, _, _ = get_data()
    optimizer = ResourceOptimizer(
        data["tasks"], data["weather"], data["supply"], data["resources"]
    )
    return optimizer.optimize(
        budget_rupiah=request.budget_rupiah or 500_000_000,
        max_extra_workers_per_task=request.max_extra_workers or 8,
        n_sim_runs=request.n_runs or 300,
    )


@app.get("/api/data/weather")
def get_weather_data():
    data, _, _ = get_data()
    return data["weather"][:90]


@app.get("/api/data/supply")
def get_supply_data():
    data, _, _ = get_data()
    return data["supply"][:90]


@app.post("/api/reset")
def reset_data():
    global PROJECT_DATA, GRAPH_ENGINE, ML_PREDICTOR
    PROJECT_DATA = None
    GRAPH_ENGINE = None
    ML_PREDICTOR = None
    get_data()
    return {"status": "reset complete"}

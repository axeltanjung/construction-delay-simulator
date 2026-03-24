import numpy as np
from typing import Dict, List, Optional
from simulation import MonteCarloSimulator


class CausalInferenceEngine:
    def __init__(self, tasks: List[Dict], weather_data: List[Dict], supply_data: List[Dict]):
        self.tasks = tasks
        self.weather_data = weather_data
        self.supply_data = supply_data

    def estimate_worker_impact(self, task_id: str, additional_workers: int,
                               n_runs: int = 500, seed: int = 42) -> Dict:
        sim_baseline = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
        baseline_result = sim_baseline.run_simulation(n_runs=n_runs, seed=seed)

        task = next((t for t in self.tasks if t["task_id"] == task_id), None)
        if not task:
            return {"error": f"Task {task_id} not found"}

        overrides = {task_id: task["required_workers"] + additional_workers}
        sim_treatment = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
        treatment_result = sim_treatment.run_simulation(
            n_runs=n_runs, worker_overrides=overrides, seed=seed
        )

        baseline_mean = baseline_result["mean_completion"]
        treatment_mean = treatment_result["mean_completion"]
        reduction_days = baseline_mean - treatment_mean
        reduction_pct = (reduction_days / baseline_mean) * 100 if baseline_mean > 0 else 0

        complexity = task["task_complexity"]
        cost_rates = {"low": 150000, "medium": 250000, "high": 400000}
        daily_cost = cost_rates[complexity]
        task_duration_est = baseline_result["task_stats"][task_id]["mean"]
        intervention_cost = additional_workers * daily_cost * task_duration_est

        return {
            "task_id": task_id,
            "task_name": task["task_name"],
            "intervention": f"Add {additional_workers} workers",
            "baseline_completion_mean": baseline_mean,
            "treatment_completion_mean": treatment_mean,
            "delay_reduction_days": round(reduction_days, 1),
            "delay_reduction_pct": round(reduction_pct, 2),
            "baseline_p90": baseline_result["p90"],
            "treatment_p90": treatment_result["p90"],
            "intervention_cost_rupiah": round(intervention_cost),
            "intervention_cost_formatted": f"Rp {intervention_cost:,.0f}",
            "confidence": "high" if n_runs >= 500 else "medium",
        }

    def estimate_weather_mitigation_impact(self, reduction_factor: float = 0.5,
                                            n_runs: int = 500, seed: int = 42) -> Dict:
        sim_baseline = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
        baseline_result = sim_baseline.run_simulation(n_runs=n_runs, seed=seed)

        weather_factor = 1.0 - reduction_factor
        sim_treatment = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
        treatment_result = sim_treatment.run_simulation(
            n_runs=n_runs, weather_factor=weather_factor, seed=seed
        )

        baseline_mean = baseline_result["mean_completion"]
        treatment_mean = treatment_result["mean_completion"]
        reduction_days = baseline_mean - treatment_mean
        reduction_pct = (reduction_days / baseline_mean) * 100 if baseline_mean > 0 else 0

        daily_mitigation_cost = 5000000
        project_days = treatment_mean
        total_cost = daily_mitigation_cost * project_days * reduction_factor

        return {
            "intervention": f"Reduce weather impact by {int(reduction_factor * 100)}%",
            "baseline_completion_mean": baseline_mean,
            "treatment_completion_mean": treatment_mean,
            "delay_reduction_days": round(reduction_days, 1),
            "delay_reduction_pct": round(reduction_pct, 2),
            "baseline_p90": baseline_result["p90"],
            "treatment_p90": treatment_result["p90"],
            "estimated_cost_rupiah": round(total_cost),
            "estimated_cost_formatted": f"Rp {total_cost:,.0f}",
        }

    def run_full_analysis(self, n_runs: int = 500, seed: int = 42) -> Dict:
        worker_impacts = []
        high_impact_tasks = [t for t in self.tasks if t["task_complexity"] in ("medium", "high")]
        for task in high_impact_tasks[:5]:
            for extra in [2, 4]:
                impact = self.estimate_worker_impact(task["task_id"], extra, n_runs=n_runs, seed=seed)
                worker_impacts.append(impact)

        weather_impacts = []
        for factor in [0.25, 0.5, 0.75]:
            impact = self.estimate_weather_mitigation_impact(factor, n_runs=n_runs, seed=seed)
            weather_impacts.append(impact)

        worker_impacts.sort(key=lambda x: x.get("delay_reduction_pct", 0), reverse=True)

        return {
            "worker_interventions": worker_impacts,
            "weather_interventions": weather_impacts,
            "top_recommendation": worker_impacts[0] if worker_impacts else None,
        }

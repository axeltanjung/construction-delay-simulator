import numpy as np
from typing import Dict, List, Optional
from simulation import MonteCarloSimulator


class ResourceOptimizer:
    def __init__(self, tasks: List[Dict], weather_data: List[Dict],
                 supply_data: List[Dict], resources: Dict):
        self.tasks = tasks
        self.task_map = {t["task_id"]: t for t in tasks}
        self.weather_data = weather_data
        self.supply_data = supply_data
        self.resources = resources
        self.cost_rates = resources.get("worker_cost_per_day", {
            "low": 150000, "medium": 250000, "high": 400000, "specialist": 500000
        })

    def _compute_intervention_cost(self, task_id: str, extra_workers: int, duration_est: float) -> float:
        task = self.task_map[task_id]
        rate = self.cost_rates.get(task["task_complexity"], 250000)
        return extra_workers * rate * duration_est

    def optimize(self, budget_rupiah: float = 500_000_000,
                 max_extra_workers_per_task: int = 8,
                 n_sim_runs: int = 300, seed: int = 42) -> Dict:
        sim_base = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
        baseline = sim_base.run_simulation(n_runs=n_sim_runs, seed=seed)
        baseline_mean = baseline["mean_completion"]
        baseline_p90 = baseline["p90"]

        candidates = []
        for task in self.tasks:
            tid = task["task_id"]
            for extra in range(1, max_extra_workers_per_task + 1):
                task_dur_est = baseline["task_stats"][tid]["mean"]
                cost = self._compute_intervention_cost(tid, extra, task_dur_est)
                if cost > budget_rupiah:
                    break
                overrides = {tid: task["required_workers"] + extra}
                sim = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
                result = sim.run_simulation(n_runs=n_sim_runs, worker_overrides=overrides, seed=seed)
                reduction = baseline_mean - result["mean_completion"]
                efficiency = reduction / cost * 1_000_000 if cost > 0 else 0
                candidates.append({
                    "task_id": tid,
                    "task_name": task["task_name"],
                    "extra_workers": extra,
                    "cost_rupiah": round(cost),
                    "delay_reduction_days": round(reduction, 1),
                    "new_mean_completion": result["mean_completion"],
                    "new_p90": result["p90"],
                    "efficiency_score": round(efficiency, 4),
                })

        candidates.sort(key=lambda x: x["efficiency_score"], reverse=True)

        allocation = {}
        total_cost = 0
        total_reduction = 0
        plan = []

        for c in candidates:
            tid = c["task_id"]
            if tid in allocation:
                continue
            if total_cost + c["cost_rupiah"] > budget_rupiah:
                continue
            allocation[tid] = c["extra_workers"]
            total_cost += c["cost_rupiah"]
            total_reduction += c["delay_reduction_days"]
            plan.append(c)

        if allocation:
            combined_overrides = {
                tid: self.task_map[tid]["required_workers"] + extra
                for tid, extra in allocation.items()
            }
            sim_final = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
            final_result = sim_final.run_simulation(
                n_runs=n_sim_runs, worker_overrides=combined_overrides, seed=seed
            )
            final_mean = final_result["mean_completion"]
            final_p90 = final_result["p90"]
        else:
            final_mean = baseline_mean
            final_p90 = baseline_p90

        tradeoff_points = []
        sorted_plan = sorted(plan, key=lambda x: x["efficiency_score"], reverse=True)
        cumulative_cost = 0
        running_overrides = {}
        for item in sorted_plan:
            tid = item["task_id"]
            running_overrides[tid] = self.task_map[tid]["required_workers"] + item["extra_workers"]
            cumulative_cost += item["cost_rupiah"]
            sim_step = MonteCarloSimulator(self.tasks, self.weather_data, self.supply_data)
            step_result = sim_step.run_simulation(
                n_runs=n_sim_runs, worker_overrides=dict(running_overrides), seed=seed
            )
            tradeoff_points.append({
                "cumulative_cost": cumulative_cost,
                "cumulative_cost_formatted": f"Rp {cumulative_cost:,.0f}",
                "mean_completion": step_result["mean_completion"],
                "p90_completion": step_result["p90"],
                "tasks_optimized": len(running_overrides),
            })

        recommendations = []
        for p in plan:
            rate = self.cost_rates.get(self.task_map[p["task_id"]]["task_complexity"], 250000)
            recommendations.append({
                "task_id": p["task_id"],
                "task_name": p["task_name"],
                "action": f"Add {p['extra_workers']} workers to {p['task_name']}",
                "extra_workers": p["extra_workers"],
                "cost_rupiah": p["cost_rupiah"],
                "cost_formatted": f"Rp {p['cost_rupiah']:,.0f}",
                "delay_reduction_days": p["delay_reduction_days"],
                "delay_reduction_pct": round(
                    (p["delay_reduction_days"] / baseline_mean) * 100, 2
                ) if baseline_mean > 0 else 0,
                "worker_daily_rate": rate,
            })

        return {
            "budget_rupiah": budget_rupiah,
            "budget_formatted": f"Rp {budget_rupiah:,.0f}",
            "baseline_mean_completion": baseline_mean,
            "baseline_p90": baseline_p90,
            "optimized_mean_completion": final_mean,
            "optimized_p90": final_p90,
            "total_cost_rupiah": total_cost,
            "total_cost_formatted": f"Rp {total_cost:,.0f}",
            "total_delay_reduction_days": round(baseline_mean - final_mean, 1),
            "total_delay_reduction_pct": round(
                ((baseline_mean - final_mean) / baseline_mean) * 100, 2
            ) if baseline_mean > 0 else 0,
            "recommendations": recommendations,
            "cost_delay_tradeoff": tradeoff_points,
            "worker_allocation": {
                tid: {"current": self.task_map[tid]["required_workers"],
                      "recommended": self.task_map[tid]["required_workers"] + extra}
                for tid, extra in allocation.items()
            },
        }

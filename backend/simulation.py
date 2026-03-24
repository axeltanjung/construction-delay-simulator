import numpy as np
from typing import Dict, List, Optional
from graph_engine import GraphEngine


class MonteCarloSimulator:
    def __init__(self, tasks: List[Dict], weather_data: List[Dict], supply_data: List[Dict]):
        self.tasks = tasks
        self.task_map = {t["task_id"]: t for t in tasks}
        self.weather_data = weather_data
        self.supply_data = supply_data

    def _sample_duration(self, task: Dict, rng: np.random.RandomState,
                         weather_factor: float = 1.0,
                         worker_override: Optional[int] = None) -> float:
        base = task["planned_duration_days"]
        complexity_mult = {"low": 1.0, "medium": 1.1, "high": 1.25}[task["task_complexity"]]
        weather_idx = rng.randint(0, len(self.weather_data))
        rain = self.weather_data[weather_idx]["rain_intensity"] * weather_factor
        weather_delay = rain * task["weather_sensitivity"] * base * 0.35

        supply_idx = rng.randint(0, len(self.supply_data))
        supply_delay = self.supply_data[supply_idx]["supply_delay_days"] * 0.4

        worker_ratio = 1.0
        if worker_override and worker_override > task["required_workers"]:
            extra = worker_override - task["required_workers"]
            worker_ratio = max(0.6, 1.0 - (extra / task["required_workers"]) * 0.3)
        elif worker_override and worker_override < task["required_workers"]:
            deficit = task["required_workers"] - worker_override
            worker_ratio = 1.0 + (deficit / task["required_workers"]) * 0.5

        noise = rng.normal(0, base * 0.07)
        duration = base * complexity_mult * worker_ratio + weather_delay + supply_delay + noise
        return max(base * 0.5, duration)

    def run_simulation(self, n_runs: int = 1000,
                       worker_overrides: Optional[Dict[str, int]] = None,
                       weather_factor: float = 1.0,
                       seed: int = 42) -> Dict:
        rng = np.random.RandomState(seed)
        completion_times = []
        task_durations = {t["task_id"]: [] for t in self.tasks}

        for _ in range(n_runs):
            sampled = {}
            for t in self.tasks:
                wo = worker_overrides.get(t["task_id"]) if worker_overrides else None
                sampled[t["task_id"]] = self._sample_duration(t, rng, weather_factor, wo)

            tasks_with_sampled = []
            for t in self.tasks:
                t_copy = dict(t)
                t_copy["planned_duration_days"] = sampled[t["task_id"]]
                tasks_with_sampled.append(t_copy)

            engine = GraphEngine(tasks_with_sampled)
            cpm = engine.compute_critical_path()
            completion_times.append(cpm["project_duration"])
            for tid, dur in sampled.items():
                task_durations[tid].append(dur)

        ct = np.array(completion_times)
        histogram_bins = np.linspace(ct.min() - 5, ct.max() + 5, 40)
        hist_counts, hist_edges = np.histogram(ct, bins=histogram_bins)

        histogram = []
        for i in range(len(hist_counts)):
            histogram.append({
                "bin_start": round(float(hist_edges[i]), 1),
                "bin_end": round(float(hist_edges[i + 1]), 1),
                "count": int(hist_counts[i]),
                "label": f"{int(hist_edges[i])}-{int(hist_edges[i + 1])}",
            })

        task_stats = {}
        for tid, durs in task_durations.items():
            d = np.array(durs)
            task_stats[tid] = {
                "mean": round(float(d.mean()), 1),
                "std": round(float(d.std()), 1),
                "p50": round(float(np.percentile(d, 50)), 1),
                "p90": round(float(np.percentile(d, 90)), 1),
                "p95": round(float(np.percentile(d, 95)), 1),
            }

        return {
            "n_runs": n_runs,
            "mean_completion": round(float(ct.mean()), 1),
            "std_completion": round(float(ct.std()), 1),
            "min_completion": round(float(ct.min()), 1),
            "max_completion": round(float(ct.max()), 1),
            "p50": round(float(np.percentile(ct, 50)), 1),
            "p75": round(float(np.percentile(ct, 75)), 1),
            "p90": round(float(np.percentile(ct, 90)), 1),
            "p95": round(float(np.percentile(ct, 95)), 1),
            "histogram": histogram,
            "task_stats": task_stats,
            "completion_times": [round(float(x), 1) for x in ct.tolist()],
        }

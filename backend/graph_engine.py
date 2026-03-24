import networkx as nx
from typing import Dict, List, Tuple, Optional
import numpy as np


class GraphEngine:
    def __init__(self, tasks: List[Dict]):
        self.tasks = {t["task_id"]: t for t in tasks}
        self.graph = nx.DiGraph()
        self._build_graph()

    def _build_graph(self):
        for tid, t in self.tasks.items():
            self.graph.add_node(tid, **t)
        for tid, t in self.tasks.items():
            for dep in t.get("dependency_ids", []):
                self.graph.add_edge(dep, tid)

    def get_topological_order(self) -> List[str]:
        return list(nx.topological_sort(self.graph))

    def compute_critical_path(self, duration_key: str = "planned_duration_days") -> Dict:
        topo = self.get_topological_order()
        earliest_start = {}
        earliest_finish = {}
        for node in topo:
            preds = list(self.graph.predecessors(node))
            if not preds:
                earliest_start[node] = 0
            else:
                earliest_start[node] = max(earliest_finish[p] for p in preds)
            earliest_finish[node] = earliest_start[node] + self.tasks[node][duration_key]

        project_duration = max(earliest_finish.values())

        latest_finish = {}
        latest_start = {}
        for node in reversed(topo):
            succs = list(self.graph.successors(node))
            if not succs:
                latest_finish[node] = project_duration
            else:
                latest_finish[node] = min(latest_start[s] for s in succs)
            latest_start[node] = latest_finish[node] - self.tasks[node][duration_key]

        slack = {}
        critical_path = []
        for node in topo:
            slack[node] = latest_start[node] - earliest_start[node]
            if abs(slack[node]) < 0.001:
                critical_path.append(node)

        return {
            "critical_path": critical_path,
            "project_duration": project_duration,
            "earliest_start": earliest_start,
            "earliest_finish": earliest_finish,
            "latest_start": latest_start,
            "latest_finish": latest_finish,
            "slack": slack,
        }

    def identify_bottlenecks(self, top_n: int = 5) -> List[Dict]:
        cpm = self.compute_critical_path()
        betweenness = nx.betweenness_centrality(self.graph)
        scores = []
        for tid in self.tasks:
            on_critical = 1.0 if tid in cpm["critical_path"] else 0.0
            dep_count = len(list(self.graph.successors(tid)))
            complexity_score = {"low": 0.2, "medium": 0.5, "high": 1.0}[self.tasks[tid]["task_complexity"]]
            score = (
                on_critical * 0.4
                + betweenness.get(tid, 0) * 0.3
                + (dep_count / max(1, len(self.tasks))) * 0.15
                + complexity_score * 0.15
            )
            scores.append({
                "task_id": tid,
                "task_name": self.tasks[tid]["task_name"],
                "bottleneck_score": round(score, 4),
                "on_critical_path": on_critical > 0,
                "betweenness_centrality": round(betweenness.get(tid, 0), 4),
                "downstream_tasks": dep_count,
                "slack": round(cpm["slack"][tid], 1),
            })
        scores.sort(key=lambda x: x["bottleneck_score"], reverse=True)
        return scores[:top_n]

    def get_graph_data(self) -> Dict:
        cpm = self.compute_critical_path()
        nodes = []
        for tid, t in self.tasks.items():
            nodes.append({
                "id": tid,
                "label": t["task_name"],
                "duration": t["planned_duration_days"],
                "actual_duration": t["actual_duration_days"],
                "complexity": t["task_complexity"],
                "on_critical_path": tid in cpm["critical_path"],
                "earliest_start": cpm["earliest_start"][tid],
                "earliest_finish": cpm["earliest_finish"][tid],
                "slack": round(cpm["slack"][tid], 1),
                "workers": t["required_workers"],
                "weather_sensitivity": t["weather_sensitivity"],
            })
        edges = []
        for u, v in self.graph.edges():
            edges.append({
                "source": u,
                "target": v,
                "is_critical": u in cpm["critical_path"] and v in cpm["critical_path"],
            })
        return {"nodes": nodes, "edges": edges}

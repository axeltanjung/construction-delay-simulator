import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import random

TASK_DEFINITIONS = [
    {"task_id": "T001", "task_name": "Site Clearing & Grading", "base_duration": 14, "complexity": "low", "workers": 8, "equipment": "excavator,bulldozer", "weather_sens": 0.8, "deps": []},
    {"task_id": "T002", "task_name": "Soil Testing & Survey", "base_duration": 7, "complexity": "medium", "workers": 4, "equipment": "survey_equipment", "weather_sens": 0.3, "deps": ["T001"]},
    {"task_id": "T003", "task_name": "Foundation Excavation", "base_duration": 21, "complexity": "high", "workers": 12, "equipment": "excavator,crane", "weather_sens": 0.9, "deps": ["T002"]},
    {"task_id": "T004", "task_name": "Foundation Concrete Pour", "base_duration": 10, "complexity": "high", "workers": 15, "equipment": "concrete_mixer,crane", "weather_sens": 0.7, "deps": ["T003"]},
    {"task_id": "T005", "task_name": "Foundation Curing", "base_duration": 28, "complexity": "low", "workers": 2, "equipment": "none", "weather_sens": 0.4, "deps": ["T004"]},
    {"task_id": "T006", "task_name": "Steel Structure Erection", "base_duration": 35, "complexity": "high", "workers": 20, "equipment": "crane,welding_equipment", "weather_sens": 0.6, "deps": ["T005"]},
    {"task_id": "T007", "task_name": "Floor Slab Construction", "base_duration": 18, "complexity": "medium", "workers": 14, "equipment": "concrete_mixer", "weather_sens": 0.7, "deps": ["T006"]},
    {"task_id": "T008", "task_name": "Wall Framing", "base_duration": 25, "complexity": "medium", "workers": 16, "equipment": "crane", "weather_sens": 0.5, "deps": ["T006"]},
    {"task_id": "T009", "task_name": "Roofing Installation", "base_duration": 20, "complexity": "high", "workers": 10, "equipment": "crane,scaffolding", "weather_sens": 0.95, "deps": ["T007", "T008"]},
    {"task_id": "T010", "task_name": "Exterior Cladding", "base_duration": 22, "complexity": "medium", "workers": 12, "equipment": "scaffolding", "weather_sens": 0.6, "deps": ["T009"]},
    {"task_id": "T011", "task_name": "Electrical Rough-In", "base_duration": 18, "complexity": "high", "workers": 8, "equipment": "none", "weather_sens": 0.1, "deps": ["T008"]},
    {"task_id": "T012", "task_name": "Plumbing Rough-In", "base_duration": 16, "complexity": "high", "workers": 6, "equipment": "none", "weather_sens": 0.1, "deps": ["T008"]},
    {"task_id": "T013", "task_name": "HVAC Installation", "base_duration": 20, "complexity": "high", "workers": 8, "equipment": "crane", "weather_sens": 0.15, "deps": ["T009"]},
    {"task_id": "T014", "task_name": "Interior Wall Finishing", "base_duration": 15, "complexity": "medium", "workers": 10, "equipment": "none", "weather_sens": 0.05, "deps": ["T011", "T012"]},
    {"task_id": "T015", "task_name": "Flooring Installation", "base_duration": 12, "complexity": "medium", "workers": 8, "equipment": "none", "weather_sens": 0.05, "deps": ["T014"]},
    {"task_id": "T016", "task_name": "Painting & Decoration", "base_duration": 14, "complexity": "low", "workers": 10, "equipment": "scaffolding", "weather_sens": 0.2, "deps": ["T014"]},
    {"task_id": "T017", "task_name": "Electrical Fixtures", "base_duration": 10, "complexity": "medium", "workers": 6, "equipment": "none", "weather_sens": 0.05, "deps": ["T014"]},
    {"task_id": "T018", "task_name": "Plumbing Fixtures", "base_duration": 8, "complexity": "medium", "workers": 5, "equipment": "none", "weather_sens": 0.05, "deps": ["T014"]},
    {"task_id": "T019", "task_name": "Landscaping", "base_duration": 14, "complexity": "low", "workers": 8, "equipment": "excavator", "weather_sens": 0.7, "deps": ["T010"]},
    {"task_id": "T020", "task_name": "Final Inspection & Handover", "base_duration": 7, "complexity": "low", "workers": 4, "equipment": "none", "weather_sens": 0.1, "deps": ["T015", "T016", "T017", "T018", "T019", "T013"]},
]


def generate_weather_data(num_days: int = 365, seed: int = 42) -> pd.DataFrame:
    rng = np.random.RandomState(seed)
    rain_intensity = np.zeros(num_days)
    for i in range(num_days):
        month = (i // 30) % 12
        if month in [10, 11, 0, 1, 2]:
            base_rain = 0.5
        elif month in [5, 6, 7]:
            base_rain = 0.1
        else:
            base_rain = 0.3
        rain_intensity[i] = np.clip(rng.beta(2, 5) * base_rain * 3, 0, 1)
        if rng.random() < 0.15:
            rain_intensity[i] = np.clip(rain_intensity[i] + rng.uniform(0.3, 0.7), 0, 1)
    return pd.DataFrame({
        "day": list(range(num_days)),
        "rain_intensity": np.round(rain_intensity, 3),
    })


def generate_supply_data(num_days: int = 365, seed: int = 42) -> pd.DataFrame:
    rng = np.random.RandomState(seed)
    supply_delay = np.zeros(num_days)
    material_score = np.ones(num_days)
    for i in range(num_days):
        if rng.random() < 0.08:
            delay = rng.randint(1, 8)
            for j in range(i, min(i + delay, num_days)):
                supply_delay[j] = max(supply_delay[j], delay - (j - i))
                material_score[j] = max(0.3, material_score[j] - rng.uniform(0.1, 0.3))
    return pd.DataFrame({
        "day": list(range(num_days)),
        "supply_delay_days": supply_delay.astype(int),
        "material_availability_score": np.round(material_score, 3),
    })


def generate_resource_data() -> Dict:
    return {
        "available_workers": 50,
        "equipment_availability": {
            "excavator": 3,
            "bulldozer": 2,
            "crane": 4,
            "concrete_mixer": 3,
            "welding_equipment": 5,
            "scaffolding": 6,
            "survey_equipment": 2,
        },
        "worker_cost_per_day": {
            "low": 150000,
            "medium": 250000,
            "high": 400000,
            "specialist": 500000,
        },
        "equipment_cost_per_day": {
            "excavator": 2500000,
            "bulldozer": 2000000,
            "crane": 5000000,
            "concrete_mixer": 1500000,
            "welding_equipment": 500000,
            "scaffolding": 300000,
            "survey_equipment": 750000,
        },
    }


def generate_tasks_with_actuals(weather_df: pd.DataFrame, supply_df: pd.DataFrame, seed: int = 42) -> List[Dict]:
    rng = np.random.RandomState(seed)
    tasks = []
    for t in TASK_DEFINITIONS:
        base = t["base_duration"]
        complexity_factor = {"low": 1.0, "medium": 1.15, "high": 1.3}[t["complexity"]]
        weather_sample = weather_df.sample(n=base, random_state=rng)["rain_intensity"].mean()
        weather_delay = weather_sample * t["weather_sens"] * base * 0.4
        supply_sample = supply_df.sample(n=min(base, len(supply_df)), random_state=rng)["supply_delay_days"].mean()
        resource_noise = rng.normal(0, base * 0.08)
        actual = base * complexity_factor + weather_delay + supply_sample * 0.5 + resource_noise
        actual = max(base * 0.7, actual)
        actual = round(actual, 1)
        tasks.append({
            "task_id": t["task_id"],
            "task_name": t["task_name"],
            "planned_duration_days": base,
            "actual_duration_days": actual,
            "dependency_ids": t["deps"],
            "task_complexity": t["complexity"],
            "required_workers": t["workers"],
            "required_equipment": t["equipment"],
            "weather_sensitivity": t["weather_sens"],
        })
    return tasks


def generate_all_data(seed: int = 42) -> Dict:
    weather = generate_weather_data(365, seed)
    supply = generate_supply_data(365, seed)
    resources = generate_resource_data()
    tasks = generate_tasks_with_actuals(weather, supply, seed)
    return {
        "tasks": tasks,
        "resources": resources,
        "weather": weather.to_dict(orient="records"),
        "supply": supply.to_dict(orient="records"),
    }

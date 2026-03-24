import numpy as np
import pandas as pd
from typing import Dict, List, Optional
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.model_selection import cross_val_score
import warnings

warnings.filterwarnings("ignore")


class DelayPredictor:
    def __init__(self):
        self.delay_classifier = None
        self.delay_regressor = None
        self.feature_names = []
        self.feature_importances = {}
        self._is_trained = False

    def _build_features(self, tasks: List[Dict], weather_data: List[Dict], supply_data: List[Dict]) -> pd.DataFrame:
        weather_df = pd.DataFrame(weather_data)
        supply_df = pd.DataFrame(supply_data)
        avg_rain = weather_df["rain_intensity"].mean()
        avg_supply_delay = supply_df["supply_delay_days"].mean()
        avg_material = supply_df["material_availability_score"].mean()

        records = []
        for t in tasks:
            complexity_num = {"low": 0, "medium": 1, "high": 2}[t["task_complexity"]]
            dep_count = len(t.get("dependency_ids", []))
            equip_count = len([e for e in t["required_equipment"].split(",") if e.strip() != "none"])
            weather_impact = avg_rain * t["weather_sensitivity"]
            resource_pressure = t["required_workers"] / 50.0
            delay_ratio = t["actual_duration_days"] / t["planned_duration_days"]
            is_delayed = 1 if delay_ratio > 1.1 else 0
            delay_days = max(0, t["actual_duration_days"] - t["planned_duration_days"])

            records.append({
                "task_id": t["task_id"],
                "planned_duration": t["planned_duration_days"],
                "complexity": complexity_num,
                "dependency_count": dep_count,
                "required_workers": t["required_workers"],
                "equipment_count": equip_count,
                "weather_sensitivity": t["weather_sensitivity"],
                "avg_rain_intensity": avg_rain,
                "weather_impact": weather_impact,
                "avg_supply_delay": avg_supply_delay,
                "avg_material_score": avg_material,
                "resource_pressure": resource_pressure,
                "is_delayed": is_delayed,
                "delay_days": delay_days,
            })
        return pd.DataFrame(records)

    def train(self, tasks: List[Dict], weather_data: List[Dict], supply_data: List[Dict]):
        df = self._build_features(tasks, weather_data, supply_data)
        self.feature_names = [
            "planned_duration", "complexity", "dependency_count",
            "required_workers", "equipment_count", "weather_sensitivity",
            "avg_rain_intensity", "weather_impact", "avg_supply_delay",
            "avg_material_score", "resource_pressure",
        ]
        X = df[self.feature_names].values
        y_class = df["is_delayed"].values
        y_reg = df["delay_days"].values

        n_samples = len(X)
        X_aug, y_class_aug, y_reg_aug = self._augment_data(X, y_class, y_reg, n_augment=200)

        self.delay_classifier = GradientBoostingClassifier(
            n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42
        )
        self.delay_classifier.fit(X_aug, y_class_aug)

        self.delay_regressor = GradientBoostingRegressor(
            n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42
        )
        self.delay_regressor.fit(X_aug, y_reg_aug)

        self.feature_importances = dict(
            zip(self.feature_names, self.delay_classifier.feature_importances_)
        )
        self._is_trained = True

    def _augment_data(self, X, y_class, y_reg, n_augment=200):
        rng = np.random.RandomState(42)
        X_list = [X]
        yc_list = [y_class]
        yr_list = [y_reg]
        for _ in range(n_augment):
            idx = rng.randint(0, len(X))
            noise = rng.normal(0, 0.05, X.shape[1]) * np.abs(X[idx])
            new_x = X[idx] + noise
            new_x = np.maximum(new_x, 0)
            X_list.append(new_x.reshape(1, -1))
            yc_list.append(np.array([y_class[idx]]))
            yr_list.append(np.array([y_reg[idx] + rng.normal(0, 0.5)]))
        return np.vstack(X_list), np.concatenate(yc_list), np.concatenate(yr_list)

    def predict(self, tasks: List[Dict], weather_data: List[Dict], supply_data: List[Dict],
                worker_overrides: Optional[Dict[str, int]] = None,
                weather_reduction: float = 0.0) -> List[Dict]:
        if not self._is_trained:
            self.train(tasks, weather_data, supply_data)

        weather_modified = weather_data
        if weather_reduction > 0:
            weather_modified = [
                {**w, "rain_intensity": w["rain_intensity"] * (1 - weather_reduction)}
                for w in weather_data
            ]

        tasks_modified = tasks
        if worker_overrides:
            tasks_modified = []
            for t in tasks:
                t_copy = dict(t)
                if t["task_id"] in worker_overrides:
                    t_copy["required_workers"] = worker_overrides[t["task_id"]]
                tasks_modified.append(t_copy)

        df = self._build_features(tasks_modified, weather_modified, supply_data)
        X = df[self.feature_names].values

        delay_probs = self.delay_classifier.predict_proba(X)
        delay_days_pred = self.delay_regressor.predict(X)

        results = []
        for i, t in enumerate(tasks_modified):
            prob = delay_probs[i][1] if delay_probs.shape[1] > 1 else delay_probs[i][0]
            results.append({
                "task_id": t["task_id"],
                "task_name": t["task_name"],
                "delay_probability": round(float(prob), 4),
                "expected_delay_days": round(max(0, float(delay_days_pred[i])), 1),
                "risk_level": "high" if prob > 0.7 else "medium" if prob > 0.4 else "low",
            })
        return results

    def get_feature_importance(self) -> List[Dict]:
        if not self.feature_importances:
            return []
        sorted_features = sorted(self.feature_importances.items(), key=lambda x: x[1], reverse=True)
        return [{"feature": f, "importance": round(v, 4)} for f, v in sorted_features]

import os
import json
import pickle
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)


class ElectricityEnsembleModel:
    """
    Wraps the pickled VotingRegressor ensemble (Random Forest + Gradient
    Boosting + Extra Trees) and the LabelEncoders it was trained with.

    Loaded once at app startup (see app.py) and reused across every
    prediction request, since re-loading a 600-tree ensemble per request
    would be far too slow.
    """

    def __init__(self, model_path, metrics_path=None):
        self.model_path = model_path
        self.metrics_path = metrics_path or os.path.join(
            os.path.dirname(model_path), "metrics.json"
        )

        self.model = None
        self.encoders = {}
        self.features = []

        self._load()

    def _load(self):
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Trained model not found at {self.model_path}. "
                "Run train_model.py first or place the .pkl file there."
            )

        with open(self.model_path, "rb") as f:
            data = pickle.load(f)

        self.model = data["model"]
        self.encoders = data.get("encoders", {})
        self.features = data.get("features", [])

    def is_ready(self):
        return self.model is not None

    def encode_row(self, raw_input: dict) -> pd.DataFrame:
        """
        Convert a raw (human-readable) input dict into the exact encoded
        row the model expects, in the exact feature order it was trained on.
        """
        row = {}

        for feature in self.features:
            value = raw_input.get(feature)

            if value is None:
                raise ValueError(f"Missing required field: {feature}")

            if feature in self.encoders:
                encoder = self.encoders[feature]
                value_str = str(value)
                if value_str not in list(encoder.classes_):
                    raise ValueError(
                        f"Invalid value '{value}' for field '{feature}'. "
                        f"Expected one of: {list(encoder.classes_)}"
                    )
                value = int(encoder.transform([value_str])[0])
            else:
                value = float(value)

            row[feature] = value

        return pd.DataFrame([row], columns=self.features)

    def predict(self, raw_input: dict) -> dict:
        """
        Returns predicted next-day consumption (kWh), a confidence score
        derived from agreement between the three base estimators, and
        each base estimator's individual prediction.
        """
        X = self.encode_row(raw_input)

        base_predictions = {}
        for name, estimator in self.model.named_estimators_.items():
            base_predictions[name] = float(estimator.predict(X)[0])

        final_prediction = float(self.model.predict(X)[0])

        values = np.array(list(base_predictions.values()))
        mean_val = values.mean() if values.mean() != 0 else 1e-6
        spread_ratio = values.std() / abs(mean_val)
        confidence = max(0.0, min(100.0, (1 - spread_ratio) * 100))

        return {
            "prediction_kwh": round(final_prediction, 3),
            "confidence_score": round(confidence, 2),
            "base_predictions": {k: round(v, 3) for k, v in base_predictions.items()},
        }

    def get_feature_importance(self, top_n=10):
        """
        Uses the Random Forest branch of the ensemble for feature
        importance (Gradient Boosting / Extra Trees also expose
        feature_importances_, RF is used as the representative signal).
        """
        rf = self.model.named_estimators_.get("Random Forest")
        if rf is None or not hasattr(rf, "feature_importances_"):
            return []

        importance_pairs = list(zip(self.features, rf.feature_importances_))
        importance_pairs.sort(key=lambda x: x[1], reverse=True)

        return [
            {"feature": name, "importance": round(float(score), 4)}
            for name, score in importance_pairs[:top_n]
        ]

    def get_model_metrics(self):
        """
        Reads evaluation metrics (R2, MAE, RMSE) from metrics.json if it
        exists (produced by train_model.py during training). Returns
        computed=False if no metrics file is present yet, rather than
        fabricating numbers.
        """
        if os.path.exists(self.metrics_path):
            with open(self.metrics_path, "r") as f:
                metrics = json.load(f)
            metrics["computed"] = True
            return metrics

        return {
            "r2_score": None,
            "mae": None,
            "rmse": None,
            "computed": False,
        }

    def get_categorical_options(self):
        """Returns dropdown options for every categorical feature, for the form."""
        options = {}
        for feature in self.features:
            if feature in self.encoders:
                options[feature] = list(self.encoders[feature].classes_)
        return options

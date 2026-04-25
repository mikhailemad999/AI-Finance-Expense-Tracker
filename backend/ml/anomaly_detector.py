"""
Anomaly Detector
Uses Isolation Forest to flag unusual transactions based on
amount, day-of-week, month, and day-of-month features.
"""
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib


class AnomalyDetector:
    def __init__(self, contamination=0.05):
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100,
        )

    def prepare_features(self, transactions) -> np.ndarray:
        """Extract feature matrix from transaction objects."""
        features = []
        for t in transactions:
            amount = float(t.amount) if hasattr(t, 'amount') else float(t['amount'])
            if hasattr(t, 'date'):
                dt = t.date
            else:
                from datetime import datetime
                dt = datetime.strptime(t['date'], '%Y-%m-%d').date()
            features.append([
                amount,
                dt.weekday(),
                dt.month,
                dt.day,
            ])
        return np.array(features)

    def train(self, transactions):
        """Fit Isolation Forest on historical transactions."""
        X = self.prepare_features(transactions)
        self.model.fit(X)

    def predict(self, transaction) -> tuple[bool, float]:
        """
        Predict whether a single transaction is anomalous.
        Returns (is_anomaly: bool, anomaly_score: float).
        """
        X = self.prepare_features([transaction])
        score = self.model.decision_function(X)[0]
        is_anomaly = self.model.predict(X)[0] == -1
        return bool(is_anomaly), round(float(score), 4)

    def predict_batch(self, transactions) -> list[tuple[bool, float]]:
        """Predict anomalies for multiple transactions."""
        X = self.prepare_features(transactions)
        scores = self.model.decision_function(X)
        predictions = self.model.predict(X)
        results = []
        for pred, score in zip(predictions, scores):
            results.append((bool(pred == -1), round(float(score), 4)))
        return results

    def save(self, path: str):
        joblib.dump(self.model, path)

    def load(self, path: str):
        self.model = joblib.load(path)

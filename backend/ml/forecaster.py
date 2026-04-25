"""
Expense Forecaster
Uses LSTM neural network to predict next N months of spending
based on historical monthly totals.
"""
import numpy as np
import os


class ExpenseForecaster:
    def __init__(self, lookback=3):
        self.lookback = lookback
        self.model = None
        self.scaler_min = 0.0
        self.scaler_max = 1.0

    def build_model(self):
        """Build LSTM model architecture."""
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout

        self.model = Sequential([
            LSTM(64, input_shape=(self.lookback, 1), return_sequences=True),
            Dropout(0.2),
            LSTM(32),
            Dropout(0.1),
            Dense(16, activation='relu'),
            Dense(1),
        ])
        self.model.compile(optimizer='adam', loss='mse', metrics=['mae'])

    def _normalize(self, data):
        """Min-max normalize data."""
        arr = np.array(data, dtype=np.float64)
        self.scaler_min = float(arr.min())
        self.scaler_max = float(arr.max())
        if self.scaler_max == self.scaler_min:
            return arr * 0
        return (arr - self.scaler_min) / (self.scaler_max - self.scaler_min)

    def _denormalize(self, value):
        """Reverse the normalization."""
        return value * (self.scaler_max - self.scaler_min) + self.scaler_min

    def prepare_sequences(self, monthly_totals):
        """Create sliding-window input/output pairs."""
        normalized = self._normalize(monthly_totals)
        X, y = [], []
        for i in range(len(normalized) - self.lookback):
            X.append(normalized[i:i + self.lookback])
            y.append(normalized[i + self.lookback])
        return np.array(X).reshape(-1, self.lookback, 1), np.array(y)

    def train(self, monthly_totals, epochs=50):
        """Train LSTM on monthly spend totals."""
        if len(monthly_totals) < self.lookback + 1:
            raise ValueError(
                f'Need at least {self.lookback + 1} months of data, '
                f'got {len(monthly_totals)}.'
            )
        X, y = self.prepare_sequences(monthly_totals)
        self.build_model()
        self.model.fit(
            X, y,
            epochs=epochs,
            batch_size=min(8, len(X)),
            verbose=0,
            validation_split=0.1 if len(X) > 5 else 0.0,
        )

    def predict_next(self, recent_months) -> float:
        """Predict the next month's spending."""
        normalized = self._normalize(recent_months)
        X = normalized[-self.lookback:].reshape(1, self.lookback, 1)
        predicted_norm = float(self.model.predict(X, verbose=0)[0][0])
        return max(0.0, self._denormalize(predicted_norm))

    def predict_n_months(self, recent_months, n=3) -> list[float]:
        """Predict the next N months of spending."""
        data = list(recent_months)
        predictions = []
        for _ in range(n):
            pred = self.predict_next(data)
            predictions.append(round(pred, 2))
            data.append(pred)
        return predictions

    def save(self, path: str):
        """Save model weights and scaler params."""
        self.model.save(path)
        # Save scaler params alongside
        import json
        meta_path = path.replace('.h5', '_meta.json')
        with open(meta_path, 'w') as f:
            json.dump({
                'scaler_min': self.scaler_min,
                'scaler_max': self.scaler_max,
                'lookback': self.lookback,
            }, f)

    def load(self, path: str):
        """Load model weights and scaler params."""
        from tensorflow.keras.models import load_model
        self.model = load_model(path)
        import json
        meta_path = path.replace('.h5', '_meta.json')
        if os.path.exists(meta_path):
            with open(meta_path) as f:
                meta = json.load(f)
                self.scaler_min = meta['scaler_min']
                self.scaler_max = meta['scaler_max']
                self.lookback = meta['lookback']

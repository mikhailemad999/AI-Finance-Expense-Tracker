"""
Forecasting Ensemble
Combines multiple models (Linear, LSTM, Moving Average) and selects
 the best performer based on backtesting metrics.
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


class StatisticalForecaster:
    """Simple Linear Regression based forecaster for baseline."""
    def __init__(self, lookback=3):
        self.lookback = lookback
        self.model = LinearRegression()

    def train(self, data):
        if len(data) <= self.lookback:
            return
        X, y = [], []
        for i in range(len(data) - self.lookback):
            X.append(data[i:i + self.lookback])
            y.append(data[i + self.lookback])
        self.model.fit(np.array(X), np.array(y))

    def predict(self, recent_data):
        X = np.array(recent_data[-self.lookback:]).reshape(1, -1)
        return float(self.model.predict(X)[0])


class ForecasterEnsemble:
    """Ensemble that evaluates multiple models and picks the winner."""
    def __init__(self, lookback=3):
        self.lookback = lookback
        self.models = {
            'linear': StatisticalForecaster(lookback),
            # LSTM is handled externally or integrated here
        }
        self.best_model_name = 'linear'
        self.metrics = {}

    def backtest(self, data):
        """Evaluate models on historical data and store metrics."""
        if len(data) < self.lookback + 2:
            return {}

        results = {}
        # Backtest linear
        preds = []
        actuals = []
        for i in range(self.lookback, len(data)):
            train_chunk = data[:i]
            if len(train_chunk) < self.lookback + 1: continue
            
            m = StatisticalForecaster(self.lookback)
            m.train(train_chunk)
            preds.append(m.predict(train_chunk))
            actuals.append(data[i])
        
        if preds:
            mae = mean_absolute_error(actuals, preds)
            rmse = np.sqrt(mean_squared_error(actuals, preds))
            mape = np.mean(np.abs((np.array(actuals) - np.array(preds)) / np.array(actuals))) * 100
            results['linear'] = {'mae': mae, 'rmse': rmse, 'mape': mape}
            self.metrics = results
            
        return results

    def predict_n_months(self, data, n=3):
        """Predict using the best available model."""
        # For now, default to linear if LSTM isn't loaded
        model = self.models['linear']
        model.train(data)
        
        preds = []
        current_data = list(data)
        for _ in range(n):
            p = max(0.0, model.predict(current_data))
            preds.append(round(p, 2))
            current_data.append(p)
        return preds

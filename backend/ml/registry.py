"""
Model Registry
Tracks model training history, versions, and performance metrics.
"""
import json
import os
from datetime import datetime


class ModelRegistry:
    def __init__(self, registry_path='ml/models/registry.json'):
        self.registry_path = registry_path
        self._ensure_exists()

    def _ensure_exists(self):
        os.makedirs(os.path.dirname(self.registry_path), exist_ok=True)
        if not os.path.exists(self.registry_path):
            with open(self.registry_path, 'w') as f:
                json.dump({'models': {}}, f)

    def log_training(self, model_name, version, metrics, parameters=None):
        """Record a training session."""
        with open(self.registry_path, 'r') as f:
            data = json.load(f)

        if model_name not in data['models']:
            data['models'][model_name] = []

        entry = {
            'timestamp': datetime.now().isoformat(),
            'version': version,
            'metrics': metrics,
            'parameters': parameters or {},
        }
        
        data['models'][model_name].append(entry)
        
        # Keep only last 10 versions per model
        data['models'][model_name] = data['models'][model_name][-10:]

        with open(self.registry_path, 'w') as f:
            json.dump(data, f, indent=2)

    def get_latest_metrics(self, model_name):
        """Retrieve metrics for the most recent version."""
        with open(self.registry_path, 'r') as f:
            data = json.load(f)
        
        history = data['models'].get(model_name, [])
        if not history:
            return None
        return history[-1]

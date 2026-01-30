import sys
import os
from unittest.mock import MagicMock, patch
import time
import pandas as pd
import numpy as np

# Mocking modules before import
mock_sklearn = MagicMock()
mock_tf = MagicMock()
mock_keras = MagicMock()

# Setup Sequential mock
class MockSequential:
    def __init__(self):
        pass
    def add(self, layer):
        pass
    def compile(self, optimizer, loss):
        pass
    def fit(self, x, y, batch_size, epochs, verbose):
        # Simulate training time
        time.sleep(1.0)
    def predict(self, x, verbose):
        # Return dummy prediction
        # Input shape: (1, look_back, features)
        # Output shape: (1, 1) -> scaled value
        return np.array([[0.5]])

mock_keras.models.Sequential = MockSequential
mock_keras.layers.LSTM = MagicMock()
mock_keras.layers.Dense = MagicMock()
mock_keras.layers.Dropout = MagicMock()

# Setup MinMaxScaler mock
class MockMinMaxScaler:
    def __init__(self, feature_range=(0,1)):
        pass
    def fit_transform(self, data):
        return data # Pass through
    def inverse_transform(self, data):
        return data # Pass through

mock_sklearn.preprocessing.MinMaxScaler = MockMinMaxScaler

# Patch sys.modules
# We need to apply the patch BEFORE importing the module under test
modules_to_patch = {
    'sklearn': mock_sklearn,
    'sklearn.preprocessing': mock_sklearn.preprocessing,
    'tensorflow': mock_tf,
    'tensorflow.keras': mock_keras,
    'tensorflow.keras.models': mock_keras.models,
    'tensorflow.keras.layers': mock_keras.layers,
}

patcher = patch.dict(sys.modules, modules_to_patch)
patcher.start()

# Now import the module to be tested
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from stock_aura.agent.prediction import HighPrecisionForecaster

def run_benchmark():
    print("Running benchmark...")

    # Create dummy dataframe
    # Needs columns: 'Close', 'Volume', 'RSI', 'MACD'
    # Length needs to be > look_back (60)
    data = {
        'Close': np.random.rand(100),
        'Volume': np.random.rand(100),
        'RSI': np.random.rand(100),
        'MACD': np.random.rand(100)
    }
    df = pd.DataFrame(data)

    # Simulate re-instantiation as used in agent/core.py
    forecaster1 = HighPrecisionForecaster()

    print("1st Call (Cold Cache)...")
    start_time = time.time()
    res1 = forecaster1.train_and_predict(df)
    t1 = time.time() - start_time
    print(f"Time taken: {t1:.4f}s")

    forecaster2 = HighPrecisionForecaster()
    print("2nd Call (Should be Hot Cache if static, or Cold if instance)...")
    start_time = time.time()
    res2 = forecaster2.train_and_predict(df)
    t2 = time.time() - start_time
    print(f"Time taken: {t2:.4f}s")

    return t1, t2

if __name__ == "__main__":
    t1, t2 = run_benchmark()
    patcher.stop()

    # If t2 is close to t1 (approx 1s), then no cache or cold cache
    if t2 > 0.5:
            print("FAIL: Cache not effective or not implemented.")
            # exit(1) # Don't exit error code yet, as we expect this to fail initially
    else:
            print("SUCCESS: Cache is working.")
            # exit(0)

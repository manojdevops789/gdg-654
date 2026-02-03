import sys
import time
from unittest.mock import MagicMock
import pandas as pd
import numpy as np
import os

# Mock dependencies BEFORE importing the module
mock_tf = MagicMock()
mock_sklearn = MagicMock()

# Setup sys.modules so the imports in prediction.py succeed
sys.modules["tensorflow"] = mock_tf

# We need to structure the mocks so that 'from tensorflow.keras.models import Sequential' works
# and returns our MockSequential class.
mock_keras = MagicMock()
mock_tf.keras = mock_keras
mock_keras_models = MagicMock()
mock_keras.models = mock_keras_models
mock_keras_layers = MagicMock()
mock_keras.layers = mock_keras_layers

# Ensure direct imports from submodules work
sys.modules["tensorflow.keras"] = mock_keras
sys.modules["tensorflow.keras.models"] = mock_keras_models
sys.modules["tensorflow.keras.layers"] = mock_keras_layers
sys.modules["sklearn"] = MagicMock()
sys.modules["sklearn.preprocessing"] = mock_sklearn

# Mock the classes used in prediction.py
class MockSequential:
    def __init__(self):
        pass
    def add(self, *args, **kwargs): pass
    def compile(self, *args, **kwargs): pass
    def fit(self, *args, **kwargs):
        print("Training model (simulating delay)...")
        time.sleep(1.0)
    def predict(self, *args, **kwargs):
        # Return shape (1, 1) as expected by the code: pred_scaled_val[0][0]
        return np.array([[0.5]])

# Assign MockSequential to the module mock
mock_keras_models.Sequential = MockSequential

# Also need to mock LSTM, Dense, Dropout
mock_keras_layers.LSTM = MagicMock()
mock_keras_layers.Dense = MagicMock()
mock_keras_layers.Dropout = MagicMock()

class MockMinMaxScaler:
    def __init__(self, feature_range=(0,1)):
        pass
    def fit_transform(self, data):
        # Return data of same shape, simple casting
        return np.array(data)
    def inverse_transform(self, data):
        return np.array(data)

mock_sklearn.MinMaxScaler = MockMinMaxScaler

# Now import the module under test
sys.path.append(os.getcwd())
try:
    from stock_aura.agent.prediction import HighPrecisionForecaster
except ImportError as e:
    print(f"Failed to import: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

def test_performance():
    forecaster = HighPrecisionForecaster()

    # Clear cache before test to ensure clean state (if running multiple times in same process)
    if hasattr(HighPrecisionForecaster, '_cache'):
        HighPrecisionForecaster._cache.clear()

    # Create dummy data
    dates = pd.date_range(start="2023-01-01", periods=200) # Need > look_back=60
    df = pd.DataFrame({
        "Close": np.random.rand(200) * 100,
        "Volume": np.random.rand(200) * 1000,
        "RSI": np.random.rand(200) * 100,
        "MACD": np.random.rand(200) * 10
    }, index=dates)

    print("First call (cold cache)...")
    start = time.time()
    res1 = forecaster.train_and_predict(df)
    duration1 = time.time() - start
    print(f"Call 1 took {duration1:.4f}s. Result len: {len(res1)}")

    print("Second call (should be cached)...")
    start = time.time()
    res2 = forecaster.train_and_predict(df)
    duration2 = time.time() - start
    print(f"Call 2 took {duration2:.4f}s. Result len: {len(res2)}")

    if duration1 >= 1.0 and duration2 < 0.1:
        print("SUCCESS: Caching is working! First call was slow, second call was fast.")
    else:
        print(f"FAILURE: Performance check failed. Duration1: {duration1}, Duration2: {duration2}")
        sys.exit(1)

if __name__ == "__main__":
    test_performance()

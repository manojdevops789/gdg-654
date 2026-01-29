
import sys
import unittest
from unittest.mock import MagicMock
import time
import pandas as pd
import numpy as np
import os

# Create mocks for tensorflow and sklearn
mock_tf = MagicMock()
mock_keras = MagicMock()
mock_tf.keras = mock_keras
mock_models = MagicMock()
mock_layers = MagicMock()
mock_keras.models = mock_models
mock_keras.layers = mock_layers

# Mock Sequential model
class MockSequential:
    def add(self, *args, **kwargs):
        pass
    def compile(self, *args, **kwargs):
        pass
    def fit(self, *args, **kwargs):
        # Simulate training time
        time.sleep(1.0)
    def predict(self, *args, **kwargs):
        # Return dummy prediction
        return np.array([[0.5]])

mock_models.Sequential = MockSequential
mock_layers.LSTM = MagicMock()
mock_layers.Dense = MagicMock()
mock_layers.Dropout = MagicMock()

mock_sklearn = MagicMock()
mock_preprocessing = MagicMock()
mock_sklearn.preprocessing = mock_preprocessing

# Mock MinMaxScaler
class MockMinMaxScaler:
    def __init__(self, feature_range=(0,1)):
        pass
    def fit_transform(self, data):
        return data # Pass through
    def inverse_transform(self, data):
        return data # Pass through

mock_preprocessing.MinMaxScaler = MockMinMaxScaler

# Apply mocks to sys.modules
sys.modules['tensorflow'] = mock_tf
sys.modules['tensorflow.keras'] = mock_keras
sys.modules['tensorflow.keras.models'] = mock_models
sys.modules['tensorflow.keras.layers'] = mock_layers
sys.modules['sklearn'] = mock_sklearn
sys.modules['sklearn.preprocessing'] = mock_preprocessing

# Now import the module under test
# We need to make sure stock_aura is in path
sys.path.append(os.getcwd())
from stock_aura.agent.prediction import HighPrecisionForecaster

class TestForecastingCache(unittest.TestCase):
    def test_caching_performance(self):
        # Create a dummy dataframe
        dates = pd.date_range(start='2020-01-01', periods=100)
        df = pd.DataFrame({
            'Close': np.random.rand(100),
            'Volume': np.random.rand(100),
            'RSI': np.random.rand(100),
            'MACD': np.random.rand(100)
        }, index=dates)

        forecaster = HighPrecisionForecaster()

        print("\n[Test] First run (should train model)...")
        start_time = time.time()
        # look_back must be < len(df)
        res1 = forecaster.train_and_predict(df, look_back=60, days_ahead=2)
        duration1 = time.time() - start_time
        print(f"[Test] First run took {duration1:.4f}s")

        print("[Test] Second run (should be cached)...")
        start_time = time.time()
        res2 = forecaster.train_and_predict(df, look_back=60, days_ahead=2)
        duration2 = time.time() - start_time
        print(f"[Test] Second run took {duration2:.4f}s")

        # Verify results are same (sanity check)
        self.assertEqual(res1, res2)

        # In current state (unoptimized), both should take > 1s
        # After optimization, duration2 should be near 0

        # If optimization works, duration2 should be significantly less than duration1
        # For now, we expect this test to SHOW the slowness, so we assert that duration2 is SLOW
        # Later we will flip this assertion.

        # Uncomment this to verify current behavior:
        # self.assertGreater(duration2, 0.9)

if __name__ == '__main__':
    unittest.main()

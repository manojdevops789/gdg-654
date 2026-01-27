
import unittest
import sys
import time
import pandas as pd
import numpy as np
from unittest.mock import MagicMock, patch

# Mock TensorFlow and Sklearn globally before imports
mock_tf = MagicMock()
mock_sklearn = MagicMock()
mock_keras = MagicMock()

sys.modules["tensorflow"] = mock_tf
sys.modules["tensorflow.keras"] = mock_keras
sys.modules["tensorflow.keras.models"] = mock_keras.models
sys.modules["tensorflow.keras.layers"] = mock_keras.layers
sys.modules["sklearn"] = mock_sklearn
sys.modules["sklearn.preprocessing"] = mock_sklearn.preprocessing

# Define Mock Sequential
class MockSequential:
    def add(self, *args, **kwargs):
        pass
    def compile(self, *args, **kwargs):
        pass
    def fit(self, *args, **kwargs):
        # Simulate training time
        time.sleep(0.1) # Short delay for test speed, but measurable
    def predict(self, *args, **kwargs):
        return np.array([[0.5]])

mock_keras.models.Sequential = MockSequential

# Define Mock MinMaxScaler
class MockMinMaxScaler:
    def __init__(self, feature_range=(0, 1)):
        pass
    def fit_transform(self, data):
        return data
    def inverse_transform(self, data):
        return data

mock_sklearn.preprocessing.MinMaxScaler = MockMinMaxScaler

# Import modules under test
from stock_aura.agent.prediction import HighPrecisionForecaster as DesktopForecaster
from backend.services.ai_engine import HighPrecisionForecaster as BackendForecaster

class TestForecasterCaching(unittest.TestCase):
    def setUp(self):
        # Clear cache before each test
        DesktopForecaster._cache.clear()
        BackendForecaster._cache.clear()

        # Create dummy dataframe
        rows = 100
        self.df = pd.DataFrame({
            'Close': np.random.rand(rows),
            'Volume': np.random.rand(rows),
            'RSI': np.random.rand(rows),
            'MACD': np.random.rand(rows)
        })

    def test_desktop_caching(self):
        forecaster = DesktopForecaster()

        # First call (should be slow ~0.1s)
        start = time.time()
        res1 = forecaster.train_and_predict(self.df, look_back=10, days_ahead=2)
        duration1 = time.time() - start

        # Second call (should be fast ~0s)
        start = time.time()
        res2 = forecaster.train_and_predict(self.df, look_back=10, days_ahead=2)
        duration2 = time.time() - start

        self.assertLess(duration2, duration1 / 2, "Caching did not reduce time significantly")
        self.assertLess(duration2, 0.05, "Cached call took too long")
        self.assertEqual(res1, res2, "Cached result differs from original")

    def test_backend_caching(self):
        forecaster = BackendForecaster()

        # First call
        start = time.time()
        res1 = forecaster.train_and_predict(self.df, look_back=10, days_ahead=2)
        duration1 = time.time() - start

        # Second call
        start = time.time()
        res2 = forecaster.train_and_predict(self.df, look_back=10, days_ahead=2)
        duration2 = time.time() - start

        self.assertLess(duration2, duration1 / 2, "Caching did not reduce time significantly")
        self.assertLess(duration2, 0.05, "Cached call took too long")
        self.assertEqual(res1, res2, "Cached result differs from original")

    def test_cache_keys(self):
        forecaster = DesktopForecaster()

        # Call with different params
        forecaster.train_and_predict(self.df, look_back=10, days_ahead=2)
        forecaster.train_and_predict(self.df, look_back=10, days_ahead=3)

        self.assertEqual(len(DesktopForecaster._cache), 2, "Cache should store different keys separately")

    def test_cache_eviction(self):
        # Reduce limit for test
        original_limit = DesktopForecaster._CACHE_LIMIT
        DesktopForecaster._CACHE_LIMIT = 2
        forecaster = DesktopForecaster()

        # Fill cache
        # We need different DataFrames to generate different keys efficiently
        for i in range(3):
            df_copy = self.df.copy()
            df_copy['Close'] = df_copy['Close'] + i # Mutate to change hash
            forecaster.train_and_predict(df_copy, look_back=10, days_ahead=2)

        self.assertLessEqual(len(DesktopForecaster._cache), 2, "Cache limit not respected")

        # Restore limit
        DesktopForecaster._CACHE_LIMIT = original_limit

if __name__ == '__main__':
    unittest.main()

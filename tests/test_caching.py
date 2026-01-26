import sys
import unittest
from unittest.mock import MagicMock

# Mock dependencies BEFORE import
sys.modules["yfinance"] = MagicMock()
sys.modules["tensorflow"] = MagicMock()
sys.modules["tensorflow.keras.models"] = MagicMock()
sys.modules["tensorflow.keras.layers"] = MagicMock()
sys.modules["sklearn.preprocessing"] = MagicMock()

# Configure mocks
mock_sequential_cls = MagicMock()
mock_sequential_instance = MagicMock()
mock_sequential_cls.return_value = mock_sequential_instance
sys.modules["tensorflow.keras.models"].Sequential = mock_sequential_cls

# Mock MinMaxScaler
mock_scaler_cls = MagicMock()
mock_scaler_instance = MagicMock()
# Must be numpy array to support [i, j] indexing
import numpy as np
mock_scaler_instance.fit_transform.return_value = np.array([[0.5, 0.5, 0.5, 0.5]] * 100)
mock_scaler_instance.inverse_transform.return_value = np.array([[100.0, 100.0, 100.0, 100.0]])
mock_scaler_cls.return_value = mock_scaler_instance
sys.modules["sklearn.preprocessing"].MinMaxScaler = mock_scaler_cls

# Import target
# We need to add the current directory to sys.path to ensure imports work if run from root
import os
sys.path.append(os.getcwd())

from stock_aura.agent.prediction import HighPrecisionForecaster as ForecasterA
from backend.services.ai_engine import HighPrecisionForecaster as ForecasterB
import pandas as pd
import numpy as np

class TestForecasterCaching(unittest.TestCase):
    def setUp(self):
        mock_sequential_cls.reset_mock()

    def test_caching_stock_aura(self):
        print("\nTesting Stock Aura Forecaster...")
        self._verify_caching(ForecasterA)

    def test_caching_backend(self):
        print("\nTesting Backend Forecaster...")
        self._verify_caching(ForecasterB)

    def _verify_caching(self, ForecasterClass):
        # Setup
        forecaster = ForecasterClass()

        # Create a dummy dataframe
        # Needs Close, Volume, RSI, MACD
        df = pd.DataFrame({
            'Close': np.random.rand(100),
            'Volume': np.random.rand(100),
            'RSI': np.random.rand(100),
            'MACD': np.random.rand(100)
        })

        # Reset mock call count just in case
        mock_sequential_cls.reset_mock()

        # Call 1
        print("Calling train_and_predict 1st time...")
        forecaster.train_and_predict(df, look_back=60, days_ahead=5)

        # Call 2
        print("Calling train_and_predict 2nd time...")
        forecaster.train_and_predict(df, look_back=60, days_ahead=5)

        # Verification
        # Sequential() is called once per training.
        # If cached, it should be called only ONCE in total.

        count = mock_sequential_cls.call_count
        print(f"Sequential call count: {count}")

        if count != 1:
            print("FAIL: Cache miss detected (model retrained).")
        else:
            print("PASS: Cache hit detected.")

        self.assertEqual(count, 1, f"Expected Sequential to be called exactly once (cached), but was called {count} times.")

if __name__ == '__main__':
    unittest.main()

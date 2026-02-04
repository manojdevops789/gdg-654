
import sys
import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import numpy as np
import time

# Mock modules before importing
sys.modules['tensorflow'] = MagicMock()
sys.modules['tensorflow.keras'] = MagicMock()
sys.modules['tensorflow.keras.models'] = MagicMock()
sys.modules['tensorflow.keras.layers'] = MagicMock()
sys.modules['sklearn'] = MagicMock()
sys.modules['sklearn.preprocessing'] = MagicMock()

# Mock specific classes
mock_min_max_scaler = MagicMock()
sys.modules['sklearn.preprocessing'].MinMaxScaler = mock_min_max_scaler

# Import the modules
from stock_aura.agent.prediction import HighPrecisionForecaster as StockAuraForecaster
from backend.services.ai_engine import HighPrecisionForecaster as BackendForecaster

class TestForecasterCaching(unittest.TestCase):
    def setUp(self):
        # Create a dummy dataframe
        dates = pd.date_range(start='2023-01-01', periods=100)
        self.df = pd.DataFrame({
            'Close': np.random.rand(100),
            'Volume': np.random.rand(100),
            'RSI': np.random.rand(100),
            'MACD': np.random.rand(100)
        }, index=dates)

        # Mock scaler setup
        mock_scaler_instance = MagicMock()
        mock_scaler_instance.fit_transform.return_value = np.zeros((100, 4))
        mock_scaler_instance.inverse_transform.return_value = np.zeros((1, 4))
        mock_min_max_scaler.return_value = mock_scaler_instance

        # Mock Sequential
        self.mock_model_instance = MagicMock()
        sys.modules['tensorflow.keras.models'].Sequential.return_value = self.mock_model_instance

    def test_stock_aura_caching(self):
        print("\nTesting Stock Aura Forecaster Caching...")
        forecaster = StockAuraForecaster()
        self._test_caching(forecaster)

    def test_backend_caching(self):
        print("\nTesting Backend Forecaster Caching...")
        forecaster = BackendForecaster()
        self._test_caching(forecaster)

    def _test_caching(self, forecaster):
        # Reset call count
        sys.modules['tensorflow.keras.models'].Sequential.reset_mock()

        # First call
        start_time = time.time()
        forecaster.train_and_predict(self.df)
        end_time = time.time()

        call_count_1 = sys.modules['tensorflow.keras.models'].Sequential.call_count
        self.assertEqual(call_count_1, 1, "Model should be trained once on first call")

        # Second call with SAME data
        start_time = time.time()
        forecaster.train_and_predict(self.df)
        end_time = time.time()

        call_count_2 = sys.modules['tensorflow.keras.models'].Sequential.call_count

        if call_count_2 == call_count_1:
             print("SUCCESS: Model creation was skipped (Cached).")
        else:
             print("FAILURE: Model creation ran again (Not Cached).")

        self.assertEqual(call_count_1, call_count_2, "Cache failed: Model was retrained.")

if __name__ == '__main__':
    unittest.main()

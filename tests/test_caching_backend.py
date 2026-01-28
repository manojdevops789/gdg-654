import unittest
from unittest.mock import MagicMock
import pandas as pd
import numpy as np
import sys

# Mock tensorflow and sklearn BEFORE importing the module
sys.modules['tensorflow'] = MagicMock()
sys.modules['tensorflow.keras'] = MagicMock()
sys.modules['tensorflow.keras.models'] = MagicMock()
sys.modules['tensorflow.keras.layers'] = MagicMock()
sys.modules['sklearn'] = MagicMock()
sys.modules['sklearn.preprocessing'] = MagicMock()

# Import the class to test
sys.path.append(".")
# backend.services.ai_engine imports yfinance etc.
from backend.services.ai_engine import HighPrecisionForecaster

class TestBackendForecasterCaching(unittest.TestCase):
    def setUp(self):
        self.forecaster = HighPrecisionForecaster()
        # Reset cache if it exists
        if hasattr(HighPrecisionForecaster, '_cache'):
            HighPrecisionForecaster._cache = {}

    def test_caching_mechanism(self):
        # Create a dummy DataFrame
        dates = pd.date_range(start='2023-01-01', periods=100)
        df = pd.DataFrame({
            'Open': np.random.rand(100),
            'High': np.random.rand(100),
            'Low': np.random.rand(100),
            'Close': np.random.rand(100),
            'Volume': np.random.rand(100),
            'RSI': np.random.rand(100),
            'MACD': np.random.rand(100)
        }, index=dates)

        # Configure fit_transform to return a real numpy array so slicing works
        mock_scaler_instance = sys.modules['sklearn.preprocessing'].MinMaxScaler.return_value
        mock_scaler_instance.fit_transform.return_value = np.zeros((100, 4))

        # Also need to mock model.predict to return something
        mock_model_instance = sys.modules['tensorflow.keras.models'].Sequential.return_value
        mock_model_instance.predict.return_value = np.array([[0.5]])

        # Also scaler.inverse_transform
        mock_scaler_instance.inverse_transform.return_value = np.array([[100.0, 0, 0, 0]])

        # Reset mock
        sys.modules['sklearn.preprocessing'].MinMaxScaler.reset_mock()

        # Call 1
        res1 = self.forecaster.train_and_predict(df)
        call_count_1 = sys.modules['sklearn.preprocessing'].MinMaxScaler.call_count

        # Call 2 (Same data)
        res2 = self.forecaster.train_and_predict(df)
        call_count_2 = sys.modules['sklearn.preprocessing'].MinMaxScaler.call_count

        self.assertEqual(call_count_2, call_count_1, "Cache failed: logic re-executed")
        self.assertIsNotNone(res1)
        self.assertEqual(res1, res2)

if __name__ == '__main__':
    unittest.main()

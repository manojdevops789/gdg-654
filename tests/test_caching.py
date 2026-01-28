import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import numpy as np
import sys
import time

# Mock tensorflow and sklearn BEFORE importing the module
sys.modules['tensorflow'] = MagicMock()
sys.modules['tensorflow.keras'] = MagicMock()
sys.modules['tensorflow.keras.models'] = MagicMock()
sys.modules['tensorflow.keras.layers'] = MagicMock()
sys.modules['sklearn'] = MagicMock()
sys.modules['sklearn.preprocessing'] = MagicMock()

# Import the class to test
# We need to add the root to sys.path to find stock_aura
sys.path.append(".")
from stock_aura.agent.prediction import HighPrecisionForecaster

class TestForecasterCaching(unittest.TestCase):
    def setUp(self):
        self.forecaster = HighPrecisionForecaster()
        # Reset cache if it exists (it's a class variable in my plan, but verifying existing state)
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

        # We need to verify that the "expensive" operation is only called once.
        # In the original code, the expensive operation is inside the try block.
        # We can verify this by checking if the 'MinMaxScaler' (which is mocked) is instantiated.

        # Configure fit_transform to return a real numpy array so slicing works
        # scaler is an instance of MinMaxScaler.
        # scaler.fit_transform(data) -> returns numpy array

        mock_scaler_instance = sys.modules['sklearn.preprocessing'].MinMaxScaler.return_value
        # features = ['Close', 'Volume', 'RSI', 'MACD'] -> 4 columns
        # scaled_data needs to have enough rows
        mock_scaler_instance.fit_transform.return_value = np.zeros((100, 4))

        # Also need to mock model.predict to return something
        mock_model_instance = sys.modules['tensorflow.keras.models'].Sequential.return_value
        # model.predict returns [[val]]
        mock_model_instance.predict.return_value = np.array([[0.5]])

        # Also scaler.inverse_transform
        mock_scaler_instance.inverse_transform.return_value = np.array([[100.0, 0, 0, 0]])

        # Reset mock
        sys.modules['sklearn.preprocessing'].MinMaxScaler.reset_mock()

        # Call 1
        print("Call 1...")
        res1 = self.forecaster.train_and_predict(df)

        # Check if MinMaxScaler was called (indicating we entered the logic)
        # Note: In the current unoptimized code, it SHOULD be called.
        # In the optimized code, it SHOULD be called.
        call_count_1 = sys.modules['sklearn.preprocessing'].MinMaxScaler.call_count

        # Call 2 (Same data)
        print("Call 2...")
        res2 = self.forecaster.train_and_predict(df)

        call_count_2 = sys.modules['sklearn.preprocessing'].MinMaxScaler.call_count

        print(f"MinMaxScaler calls: Call 1 -> {call_count_1}, Call 2 -> {call_count_2}")

        # In UNOPTIMIZED code, call_count_2 should be call_count_1 * 2 (or +1)
        # In OPTIMIZED code, call_count_2 should be equal to call_count_1 (did not increase)

        # For now, we assert that they ARE equal, which will FAIL until I implement the optimization.
        # Or I can just print the result and verify manually.
        # I'll assert equality to fail first (TDDish).

        self.assertEqual(call_count_2, call_count_1, "Cache failed: logic re-executed")
        self.assertIsNotNone(res1)
        self.assertEqual(res1, res2)

if __name__ == '__main__':
    unittest.main()

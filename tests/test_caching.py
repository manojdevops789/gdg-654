import sys
import os
import time
import unittest
from unittest.mock import MagicMock
import pandas as pd
import numpy as np

# Mock heavy dependencies BEFORE importing the module
sys.modules["tensorflow"] = MagicMock()
sys.modules["tensorflow.keras"] = MagicMock()
sys.modules["tensorflow.keras.models"] = MagicMock()
sys.modules["tensorflow.keras.layers"] = MagicMock()
sys.modules["sklearn"] = MagicMock()
sys.modules["sklearn.preprocessing"] = MagicMock()

# Setup mocks to simulate work
mock_model = MagicMock()
def slow_fit(*args, **kwargs):
    time.sleep(0.5) # Simulate training delay
mock_model.fit.side_effect = slow_fit
mock_model.predict.return_value = np.array([[0.5]]) # Dummy prediction

sys.modules["tensorflow.keras.models"].Sequential.return_value = mock_model

mock_scaler = MagicMock()
mock_scaler.fit_transform.return_value = np.zeros((100, 4)) # Dummy scaled data
mock_scaler.inverse_transform.return_value = np.array([[100.0]]) # Dummy price

sys.modules["sklearn.preprocessing"].MinMaxScaler.return_value = mock_scaler

# Add repo root to path
sys.path.insert(0, os.getcwd())

try:
    from stock_aura.agent.prediction import HighPrecisionForecaster
except ImportError:
    # Handle the case where the import fails for other reasons or if the mocking didn't work as expected
    # But usually, if we mock sys.modules, the try/except in the file will succeed (finding the mocks)
    # or fail if it can't find them (which it should find).
    # However, the file does `from sklearn.preprocessing import ...`.
    # Our mocks need to support that.
    pass

class TestForecasterCaching(unittest.TestCase):
    def test_caching(self):
        print("\nTesting HighPrecisionForecaster Caching...")
        forecaster = HighPrecisionForecaster()

        # Create dummy DF with enough rows (needs > look_back=60)
        df = pd.DataFrame({
            'Close': np.random.rand(200),
            'Volume': np.random.rand(200),
            'RSI': np.random.rand(200),
            'MACD': np.random.rand(200)
        })

        print("First call (uncached)...")
        start = time.time()
        res1 = forecaster.train_and_predict(df)
        t1 = time.time() - start
        print(f"Time: {t1:.4f}s")

        print("Second call (should be cached)...")
        start = time.time()
        res2 = forecaster.train_and_predict(df)
        t2 = time.time() - start
        print(f"Time: {t2:.4f}s")

        if not res1:
            print("WARNING: First call returned empty. Check mock setup or logic.")

        # Assertions
        # 1. Speedup
        self.assertLess(t2, 0.1, "Second call should be instant (<0.1s)")
        if t1 > 0.4:
             self.assertLess(t2, t1 * 0.1, "Second call should be significantly faster")

        # 2. Correctness (results should be identical)
        self.assertEqual(res1, res2, "Cached result should match original result")

if __name__ == "__main__":
    unittest.main()

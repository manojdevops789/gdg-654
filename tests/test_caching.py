import sys
import time
import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import numpy as np

class TestForecasterCaching(unittest.TestCase):
    def setUp(self):
        # Create a dummy dataframe
        dates = pd.date_range(start="2023-01-01", periods=100)
        data = {
            'Close': np.random.rand(100) * 100,
            'Volume': np.random.rand(100) * 1000,
            'RSI': np.random.rand(100) * 100,
            'MACD': np.random.rand(100) * 10,
        }
        self.df = pd.DataFrame(data, index=dates)

    def test_caching_performance(self):
        # Use patch.dict for sys.modules to isolate mocking
        mock_modules = {
            "tensorflow": MagicMock(),
            "tensorflow.keras": MagicMock(),
            "tensorflow.keras.models": MagicMock(),
            "tensorflow.keras.layers": MagicMock(),
            "sklearn": MagicMock(),
            "sklearn.preprocessing": MagicMock()
        }

        with patch.dict(sys.modules, mock_modules):
            # We need to ensure the module is re-imported if it was already loaded
            if 'stock_aura.agent.prediction' in sys.modules:
                del sys.modules['stock_aura.agent.prediction']

            from stock_aura.agent.prediction import HighPrecisionForecaster

            # Setup the mocks to simulate delay
            with patch('stock_aura.agent.prediction.Sequential') as MockSequential, \
                 patch('stock_aura.agent.prediction.MinMaxScaler') as MockScaler:

                mock_model = MockSequential.return_value

                # Simulate expensive training
                def expensive_fit(*args, **kwargs):
                    time.sleep(0.5)

                mock_model.fit.side_effect = expensive_fit
                # Also mock predict to return something valid
                mock_model.predict.return_value = np.array([[0.5]])

                scaler_instance = MockScaler.return_value
                scaler_instance.fit_transform.return_value = np.random.rand(100, 4)
                scaler_instance.inverse_transform.return_value = np.array([[100.0]])

                forecaster = HighPrecisionForecaster()

                print("\n[Test] First call (should be slow)...")
                start_time = time.time()
                res1 = forecaster.train_and_predict(self.df)
                duration1 = time.time() - start_time
                print(f"[Test] First call took: {duration1:.4f}s")

                # Verify it actually called fit
                self.assertTrue(mock_model.fit.called, "Model.fit was not called!")
                mock_model.fit.reset_mock()

                print("[Test] Second call (should be fast if cached)...")
                start_time = time.time()
                # Create a NEW instance to test class-level caching
                forecaster2 = HighPrecisionForecaster()
                res2 = forecaster2.train_and_predict(self.df)
                duration2 = time.time() - start_time
                print(f"[Test] Second call took: {duration2:.4f}s")

                # Check results equality
                self.assertEqual(res1, res2)

                # Assertion for performance
                if duration2 < 0.1:
                    print("[PASS] Caching is working!")
                else:
                    print("[FAIL] Caching is NOT working (Too slow).")
                    self.fail("Second call was too slow, caching implementation failed or missing.")

if __name__ == '__main__':
    unittest.main()

import sys
from unittest.mock import MagicMock, patch
import unittest
import pandas as pd
import numpy as np
import os

# Suppress TF logs
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# --- Mocking Dependencies Setup ---
# We must mock these BEFORE importing the modules under test,
# because they import these at the top level.

mock_sklearn = MagicMock()
mock_sklearn.preprocessing = MagicMock()
sys.modules['sklearn'] = mock_sklearn
sys.modules['sklearn.preprocessing'] = mock_sklearn.preprocessing

mock_tf = MagicMock()
mock_tf.keras = MagicMock()
mock_tf.keras.models = MagicMock()
mock_tf.keras.layers = MagicMock()
sys.modules['tensorflow'] = mock_tf
sys.modules['tensorflow.keras'] = mock_tf.keras
sys.modules['tensorflow.keras.models'] = mock_tf.keras.models
sys.modules['tensorflow.keras.layers'] = mock_tf.keras.layers

# Define mocks for classes used in the code
class MockMinMaxScaler:
    def __init__(self, feature_range=(0,1)): pass
    def fit_transform(self, data): return data
    def inverse_transform(self, data): return data

class MockSequential:
    def __init__(self):
        self.fit_call_count = 0
    def add(self, *args, **kwargs): pass
    def compile(self, *args, **kwargs): pass
    def fit(self, *args, **kwargs):
        self.fit_call_count += 1
    def predict(self, *args, **kwargs):
        # Return dummy prediction in shape (batch, features)
        # The code expects pred_scaled_val[0][0]
        return np.zeros((1, 1))

# Attach classes to mocks
mock_sklearn.preprocessing.MinMaxScaler = MockMinMaxScaler
mock_tf.keras.models.Sequential = MockSequential
mock_tf.keras.layers.LSTM = MagicMock()
mock_tf.keras.layers.Dense = MagicMock()
mock_tf.keras.layers.Dropout = MagicMock()

# --- Imports under test ---
# We need to add the repo root to sys.path if not present
sys.path.append(os.getcwd())

try:
    import stock_aura.agent.prediction as stock_pred
    import backend.services.ai_engine as backend_engine
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

class TestCaching(unittest.TestCase):

    def _test_caching(self, module):
        module_name = module.__name__
        print(f"\nTesting caching for {module_name}...")

        # We capture instances of MockSequential to count calls
        instances = []
        def SideEffectSequential():
            m = MockSequential()
            instances.append(m)
            return m

        # Patch the Sequential class in the module
        # Note: Since the module imported 'Sequential' from 'tensorflow.keras.models',
        # we must patch it in the module's namespace.
        with patch.object(module, 'Sequential', side_effect=SideEffectSequential):
            forecaster = module.HighPrecisionForecaster()

            # Create dummy dataframe
            df = pd.DataFrame({
                'Close': np.random.rand(100),
                'Volume': np.random.rand(100),
                'RSI': np.random.rand(100),
                'MACD': np.random.rand(100)
            })

            # First Call
            res1 = forecaster.train_and_predict(df, look_back=10, days_ahead=2)

            # Second Call (Same Data)
            res2 = forecaster.train_and_predict(df, look_back=10, days_ahead=2)

            total_fits = sum(inst.fit_call_count for inst in instances)
            print(f"[{module_name}] Total model.fit() calls: {total_fits}")

            # Verify results match
            self.assertEqual(res1, res2, "Results should match for cached call")

            # Verify optimization (Should be 1 call)
            # If not optimized, this will be 2.
            self.assertEqual(total_fits, 1, f"[{module_name}] Expected 1 training run, but got {total_fits}")

    def test_stock_aura_caching(self):
        self._test_caching(stock_pred)

    def test_backend_caching(self):
        self._test_caching(backend_engine)

if __name__ == '__main__':
    unittest.main()

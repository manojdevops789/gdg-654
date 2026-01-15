
import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Mock dependencies
mock_pd = MagicMock()
mock_np = MagicMock()
mock_yf = MagicMock()
mock_tf = MagicMock()
mock_sklearn = MagicMock()

sys.modules['pandas'] = mock_pd
sys.modules['numpy'] = mock_np
sys.modules['yfinance'] = mock_yf
sys.modules['tensorflow'] = mock_tf
sys.modules['sklearn'] = mock_sklearn
sys.modules['sklearn.preprocessing'] = MagicMock()
sys.modules['tensorflow.keras'] = MagicMock()
sys.modules['tensorflow.keras.models'] = MagicMock()
sys.modules['tensorflow.keras.layers'] = MagicMock()

# Configure imports for ai_engine
# We need to make sure Sequential is available
sys.modules['tensorflow.keras.models'].Sequential = MagicMock()

sys.path.append(os.getcwd())

# Import module
from backend.services.ai_engine import HighPrecisionForecaster

class TestAiEngineCaching(unittest.TestCase):
    def setUp(self):
        # Reset cache if it exists
        if hasattr(HighPrecisionForecaster, '_cache'):
            HighPrecisionForecaster._cache = {}

        self.forecaster = HighPrecisionForecaster()
        self.mock_df = MagicMock()
        self.mock_df.__len__.return_value = 100

        # Setup df.index[-1]
        self.mock_df.index = MagicMock()
        self.mock_df.index.__getitem__ = MagicMock(return_value="2023-10-27")

        # Setup df['Close'].iloc[-1]
        self.close_series = MagicMock()
        self.close_series.iloc = MagicMock()
        self.close_series.iloc.__getitem__ = MagicMock(return_value=150.0)

        def df_getitem(key):
            if key == 'Close':
                return self.close_series
            # For features extraction df[features].values
            val = MagicMock()
            val.values = MagicMock()
            return val

        self.mock_df.__getitem__ = MagicMock(side_effect=df_getitem)
        self.mock_df.empty = False

    def test_caching_logic(self):
        # Patch Sequential where it is imported in ai_engine
        # Since it was imported using 'from ... import ...', we patch it in ai_engine namespace
        with patch('backend.services.ai_engine.Sequential') as MockSequential:

            # 1. First Call
            print("--- First Call ---")
            self.forecaster.train_and_predict(self.mock_df)

            initial_count = MockSequential.call_count
            print(f"Sequential calls: {initial_count}")

            # 2. Second Call (Should use cache if implemented)
            print("--- Second Call ---")
            self.forecaster.train_and_predict(self.mock_df)

            final_count = MockSequential.call_count
            print(f"Sequential calls: {final_count}")

            # Check if cache exists and was used
            has_cache = hasattr(HighPrecisionForecaster, '_cache')
            print(f"Has cache: {has_cache}")

            if has_cache:
                self.assertEqual(final_count, initial_count, "Sequential should not be called again if cached")
                self.assertGreater(initial_count, 0, "Sequential should be called at least once")
            else:
                print("Cache not implemented yet.")
                # Current behavior: it calls it twice
                self.assertEqual(final_count, initial_count * 2)

if __name__ == '__main__':
    unittest.main()

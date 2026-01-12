import sys
import unittest
from unittest.mock import MagicMock, patch
import time

# Mock external heavy libraries
sys.modules["pandas"] = MagicMock()
sys.modules["yfinance"] = MagicMock()
sys.modules["sklearn"] = MagicMock()
sys.modules["sklearn.preprocessing"] = MagicMock()
sys.modules["tensorflow"] = MagicMock()
sys.modules["tensorflow.keras"] = MagicMock()
sys.modules["tensorflow.keras.models"] = MagicMock()
sys.modules["tensorflow.keras.layers"] = MagicMock()

# Setup mocks
mock_scaler = MagicMock()
sys.modules["sklearn.preprocessing"].MinMaxScaler.return_value = mock_scaler

mock_model = MagicMock()
sys.modules["tensorflow.keras.models"].Sequential.return_value = mock_model

# Mock Numpy
mock_np = MagicMock()
sys.modules["numpy"] = mock_np
# np.array should return a MagicMock that we can pass to fit
mock_np.array.return_value = MagicMock()
# np.append should return a MagicMock
mock_np.append.return_value = MagicMock()
mock_np.zeros.return_value = MagicMock()

# Import module
from stock_aura.agent.prediction import HighPrecisionForecaster

class TestForecasterPerformance(unittest.TestCase):
    def setUp(self):
        self.forecaster = HighPrecisionForecaster()
        self.mock_df = MagicMock()

        # Mock dataframe behavior
        # df[features].values
        self.mock_df.__getitem__.return_value = MagicMock()
        self.mock_df.__getitem__.return_value.values = MagicMock()

        # Setup Scaled Data Mock
        self.mock_scaled_data = MagicMock()
        self.mock_scaled_data.__len__.return_value = 100

        # Mock item returned by slice/index
        self.mock_item = MagicMock()
        self.mock_item.reshape.return_value = MagicMock()
        self.mock_item.copy.return_value = MagicMock()

        # When indexing the item (e.g. item[-1] or item[i, 0]), return another mock
        # This mock must allow setting item (new_row[0] = ...)
        self.mock_sub_item = MagicMock()
        self.mock_item.__getitem__.return_value = self.mock_sub_item

        # Support recursive indexing
        self.mock_sub_item.__getitem__.return_value = self.mock_sub_item
        self.mock_sub_item.copy.return_value = self.mock_sub_item

        def scaled_getitem(key):
            # Return a mock for everything
            return self.mock_item

        self.mock_scaled_data.__getitem__.side_effect = scaled_getitem

        mock_scaler.fit_transform.return_value = self.mock_scaled_data

        # Reset mocks
        mock_model.reset_mock()
        mock_model.fit.reset_mock()

        # Mock predict
        mock_model.predict.return_value = [[0.6]]
        mock_scaler.inverse_transform.return_value = [[100.0, 0, 0, 0]]

        # Setup Cache Key stuff
        self.close_col = MagicMock()
        self.close_col.iloc = MagicMock()
        self.close_col.iloc.__getitem__.return_value = 150.0

        def df_getitem(key):
            if key == 'Close':
                return self.close_col
            return MagicMock()
        self.mock_df.__getitem__.side_effect = df_getitem
        self.mock_df.__len__.return_value = 100
        self.mock_df.index = [i for i in range(100)]
        self.mock_df.empty = False

    def test_caching_performance(self):
        # Simulate training time
        def slow_fit(*args, **kwargs):
            time.sleep(0.1)

        mock_model.fit.side_effect = slow_fit

        # First call
        print("Starting Call 1...")
        start_time = time.time()
        self.forecaster.train_and_predict(self.mock_df, look_back=60, days_ahead=5)
        duration_1 = time.time() - start_time
        print(f"Call 1 finished in {duration_1:.4f}s")

        self.assertEqual(mock_model.fit.call_count, 1, "Model should be trained on first call")

        # Second call with SAME dataframe
        print("Starting Call 2...")
        start_time = time.time()
        self.forecaster.train_and_predict(self.mock_df, look_back=60, days_ahead=5)
        duration_2 = time.time() - start_time
        print(f"Call 2 finished in {duration_2:.4f}s")

        self.assertEqual(mock_model.fit.call_count, 1, "Model should NOT be retrained (optimized). Call count remains 1.")

        # Verify it was fast
        self.assertLess(duration_2, 0.05, "Second call should be instant")

if __name__ == '__main__':
    unittest.main()

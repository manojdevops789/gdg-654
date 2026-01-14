import unittest
from unittest.mock import MagicMock, patch
import sys

# 1. Mock dependencies BEFORE importing the module under test
mock_tf = MagicMock()
mock_sklearn = MagicMock()
mock_yfinance = MagicMock()
mock_pandas = MagicMock()
mock_numpy = MagicMock()

# Configure Numpy Mock
mock_np_array = MagicMock()
mock_np_array.shape = (100, 60, 4) # Dummy shape
mock_numpy.array.return_value = mock_np_array
mock_numpy.zeros.return_value = MagicMock()
mock_numpy.append.return_value = MagicMock()

# Configure Pandas Mock
class MockDataFrame(MagicMock):
    def __len__(self):
        return 200 # Must be > look_back

    @property
    def values(self):
        return MagicMock() # df.values

mock_pandas.DataFrame = MockDataFrame

module_patches = {
    'tensorflow': mock_tf,
    'tensorflow.keras': MagicMock(),
    'tensorflow.keras.models': MagicMock(),
    'tensorflow.keras.layers': MagicMock(),
    'sklearn': mock_sklearn,
    'sklearn.preprocessing': MagicMock(),
    'yfinance': mock_yfinance,
    'pandas': mock_pandas,
    'numpy': mock_numpy
}

# Apply mocks to sys.modules for the entire duration of the test run
with patch.dict(sys.modules, module_patches):
    import stock_aura.agent.prediction
    from stock_aura.agent.prediction import HighPrecisionForecaster

class TestPredictionCache(unittest.TestCase):
    def setUp(self):
        self.forecaster = HighPrecisionForecaster()
        # Clear cache if it exists
        if hasattr(self.forecaster, '_cache'):
            self.forecaster._cache.clear()

    def test_caching_mechanism(self):
        # Setup Mock DataFrame
        mock_df = MagicMock()
        mock_df.__len__.return_value = 200
        mock_df.index = [f"2023-10-{i}" for i in range(1, 201)] # Simple index

        # Mock Close column for last value
        mock_close = MagicMock()
        mock_close.iloc = MagicMock()
        # Make sure iloc[-1] returns a hashable value (float)
        mock_close.iloc.__getitem__.return_value = 150.50

        # Configure __getitem__ to return mock_close when key is 'Close'
        def df_getitem(key):
            if key == 'Close':
                return mock_close
            return MagicMock() # Other columns

        mock_df.__getitem__.side_effect = df_getitem

        prediction_module = stock_aura.agent.prediction

        # Setup Internal Mocks for the method using patch.object
        with patch.object(prediction_module, 'Sequential') as MockSequential, \
             patch.object(prediction_module, 'MinMaxScaler') as MockScaler:

            # Configure Model
            mock_model = MockSequential.return_value
            mock_model.fit = MagicMock()
            # Predict returns [[value]]
            mock_model.predict.return_value = [[0.5]]

            # Configure Scaler
            mock_scaler = MockScaler.return_value
            # fit_transform returns a mock array that supports slicing and len
            mock_scaled_data = MagicMock()
            mock_scaled_data.__len__.return_value = 200

            # Support slicing [i-look_back:i]
            # We just need it to return SOMETHING that numpy.array can handle
            mock_scaled_data.__getitem__.return_value = MagicMock()

            mock_scaler.fit_transform.return_value = mock_scaled_data
            mock_scaler.inverse_transform.return_value = [[155.0]]

            # --- EXECUTION ---

            # Call 1
            print("Calling train_and_predict (1st time)")
            self.forecaster.train_and_predict(mock_df)

            # Call 2 (Same Data)
            print("Calling train_and_predict (2nd time)")
            self.forecaster.train_and_predict(mock_df)

            # --- VERIFICATION ---

            # Check how many times fit was called
            print(f"Model.fit call count: {mock_model.fit.call_count}")

            self.assertEqual(mock_model.fit.call_count, 1, "Should use cache and not retrain")

if __name__ == '__main__':
    unittest.main()

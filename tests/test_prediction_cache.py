
import sys
from unittest.mock import MagicMock, patch
import time

# 1. Setup Mocks
mock_pandas = MagicMock()
mock_numpy = MagicMock()
mock_yfinance = MagicMock()
mock_sklearn = MagicMock()
mock_tf = MagicMock()

# Configure mocks to simulate "work"
mock_df = MagicMock()
mock_subset = MagicMock()
mock_subset.values = [[1.0, 100.0, 50.0, 0.5]] * 100
mock_df.__getitem__.return_value = mock_subset
mock_df.__len__.return_value = 100
mock_df.index = [i for i in range(100)]

# Mock access to 'Close' column for cache key if needed
mock_col = MagicMock()
mock_col.iloc.__getitem__.return_value = 123.45
mock_df.__getitem__.side_effect = lambda key: mock_col if key == 'Close' else mock_subset

# Mock Scaler
mock_scaler = MagicMock()

# scaled_data needs to handle slicing and have .reshape
mock_scaled_data = MagicMock()
mock_scaled_data.__len__.return_value = 100

# When sliced, it should return an object that has .reshape and is indexable
mock_slice = MagicMock()
mock_slice.reshape.return_value = MagicMock() # reshaped input for predict
mock_slice.__getitem__.return_value = [0.5]*4 # accessing last row
mock_slice.copy.return_value = [0.5]*4

mock_scaled_data.__getitem__.return_value = mock_slice

mock_scaler.fit_transform.return_value = mock_scaled_data
mock_scaler.inverse_transform.return_value = [[150.0]]

mock_sklearn.preprocessing.MinMaxScaler.return_value = mock_scaler

# Mock Numpy
mock_numpy.array.return_value = MagicMock(shape=(40, 60, 4))
# np.append returns a new sequence, which must also support reshape/slicing
mock_numpy.append.return_value = mock_slice
mock_numpy.zeros.return_value = MagicMock()

# Mock Model
mock_model = MagicMock()
def slow_fit(*args, **kwargs):
    time.sleep(1.0)
mock_model.fit.side_effect = slow_fit
# predict returns scaled prediction
mock_model.predict.return_value = [[0.5]]

mock_tf.keras.models.Sequential.return_value = mock_model

# Apply mocks
modules_to_patch = {
    'pandas': mock_pandas,
    'numpy': mock_numpy,
    'yfinance': mock_yfinance,
    'sklearn': mock_sklearn,
    'sklearn.preprocessing': mock_sklearn.preprocessing,
    'tensorflow': mock_tf,
    'tensorflow.keras.models': mock_tf.keras.models,
    'tensorflow.keras.layers': mock_tf.keras.layers,
}

with patch.dict(sys.modules, modules_to_patch):
    try:
        import os
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
        from stock_aura.agent.prediction import HighPrecisionForecaster
    except ImportError as e:
        print(f"Import failed: {e}")
        sys.exit(1)

    def test_caching_performance():
        print("Initializing Forecaster...")
        forecaster = HighPrecisionForecaster()

        print("--- Run 1 (Cold Start) ---")
        start_time = time.time()
        result1 = forecaster.train_and_predict(mock_df)
        end_time = time.time()
        duration1 = end_time - start_time
        print(f"Time: {duration1:.4f}s")
        print(f"Result: {result1}")

        print("\n--- Run 2 (Should be Cached) ---")
        start_time = time.time()
        result2 = forecaster.train_and_predict(mock_df)
        end_time = time.time()
        duration2 = end_time - start_time
        print(f"Time: {duration2:.4f}s")
        print(f"Result: {result2}")

        if duration1 > 0.9 and duration2 < 0.1:
             print("\n[SUCCESS] Cache is working! Significant speedup detected.")
        elif duration1 < 0.9:
             print("\n[FAIL] Run 1 was too fast.")
        else:
             print("\n[FAIL] No significant speedup.")

    if __name__ == "__main__":
        test_caching_performance()

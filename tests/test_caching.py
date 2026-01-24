import sys
from unittest.mock import MagicMock
import time
import pandas as pd
import numpy as np

# Mock dependencies
mock_tf = MagicMock()
mock_sklearn = MagicMock()
mock_scaler = MagicMock()
mock_scaler.return_value.fit_transform.return_value = np.zeros((100, 4)) # Dummy scaled data
mock_scaler.return_value.inverse_transform.return_value = [[100.0, 0, 0, 0]]

# Simulate slow training
def slow_fit(*args, **kwargs):
    time.sleep(0.5)

mock_model = MagicMock()
mock_model.return_value.fit.side_effect = slow_fit
mock_model.return_value.predict.return_value = [[0.5]] # Dummy prediction

mock_tf.keras.models.Sequential = mock_model
sys.modules["tensorflow"] = mock_tf
sys.modules["tensorflow.keras.models"] = mock_tf.keras.models
sys.modules["tensorflow.keras.layers"] = mock_tf.keras.layers
sys.modules["sklearn.preprocessing"] = mock_sklearn
mock_sklearn.MinMaxScaler = mock_scaler

# Now import the module under test
# We need to make sure the import sees our mocks
from stock_aura.agent.prediction import HighPrecisionForecaster

# Create dummy dataframe
df = pd.DataFrame({
    'Close': np.random.rand(200),
    'Volume': np.random.rand(200),
    'RSI': np.random.rand(200),
    'MACD': np.random.rand(200)
})

forecaster = HighPrecisionForecaster()

print("First run (uncached)...")
start = time.time()
result1 = forecaster.train_and_predict(df)
t1 = time.time() - start
print(f"First run took: {t1:.4f}s")
print(f"Result1: {result1}")

print("Second run (should be cached)...")
start = time.time()
result2 = forecaster.train_and_predict(df)
t2 = time.time() - start
print(f"Second run took: {t2:.4f}s")
print(f"Result2: {result2}")

if not result1:
    print("FAILURE: Result1 is empty. Mocks didn't work.")
    sys.exit(1)

if t1 < 0.4:
    print("FAILURE: First run was too fast. Mocks didn't delay.")
    sys.exit(1)

if t2 < 0.1:
    print("SUCCESS: Caching works!")
else:
    print("FAILURE: Caching not effective. Second run took too long.")

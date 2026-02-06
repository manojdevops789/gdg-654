import sys
import time
import numpy as np
import pandas as pd
from unittest.mock import MagicMock

# Mock modules
sys.modules["tensorflow"] = MagicMock()
sys.modules["tensorflow.keras"] = MagicMock()
sys.modules["tensorflow.keras.models"] = MagicMock()
sys.modules["tensorflow.keras.layers"] = MagicMock()
sys.modules["sklearn"] = MagicMock()
sys.modules["sklearn.preprocessing"] = MagicMock()
sys.modules["yfinance"] = MagicMock()

# Setup mocks
mock_scaler = MagicMock()
# shape should match input length. 200 rows, 4 cols
mock_scaler.fit_transform.return_value = np.zeros((200, 4))
mock_scaler.inverse_transform.return_value = [[100.0]]

mock_min_max_scaler = MagicMock(return_value=mock_scaler)
sys.modules["sklearn.preprocessing"].MinMaxScaler = mock_min_max_scaler

mock_model = MagicMock()
# predict returns (1, 1)
mock_model.predict.return_value = np.array([[0.5]])

# Make fit slow
def slow_fit(*args, **kwargs):
    time.sleep(1.0)
mock_model.fit.side_effect = slow_fit

mock_sequential = MagicMock(return_value=mock_model)
sys.modules["tensorflow.keras.models"].Sequential = mock_sequential

# Now import
from stock_aura.agent.prediction import HighPrecisionForecaster as Forecaster1
from backend.services.ai_engine import HighPrecisionForecaster as Forecaster2

def run_benchmark(ForecasterClass, name):
    print(f"\n--- Benchmarking {name} ---")
    df = pd.DataFrame({
        'Close': np.random.rand(200),
        'Volume': np.random.rand(200),
        'RSI': np.random.rand(200),
        'MACD': np.random.rand(200)
    })

    forecaster = ForecasterClass()

    print("First call (should train)...")
    start = time.time()
    res1 = forecaster.train_and_predict(df)
    end = time.time()
    dur1 = end - start
    print(f"First call took {dur1:.4f}s")

    print("Second call (should be cached)...")
    start = time.time()
    res2 = forecaster.train_and_predict(df)
    end = time.time()
    dur2 = end - start
    print(f"Second call took {dur2:.4f}s")

    if dur2 < 0.1 and dur1 > 0.9:
        print(f"SUCCESS: Caching working for {name}!")
        return True
    elif dur2 > 0.9:
        print(f"FAILURE: No caching detected for {name}.")
        return False
    else:
        print(f"UNCLEAR result for {name}.")
        return False

if __name__ == "__main__":
    success1 = run_benchmark(Forecaster1, "stock_aura.agent.prediction")
    success2 = run_benchmark(Forecaster2, "backend.services.ai_engine")

    if success1 and success2:
        print("\nALL TESTS PASSED.")
        sys.exit(0)
    else:
        print("\nSOME TESTS FAILED.")
        sys.exit(1)

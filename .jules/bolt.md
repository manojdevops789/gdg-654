## 2025-05-23 - Duplicate Training in HighPrecisionForecaster
**Learning:** `HighPrecisionForecaster` was retraining the LSTM model on every prediction request, causing massive performance overhead. Since the class is re-instantiated frequently in `agent/core.py`, a class-level cache was necessary.
**Action:** Implemented a class-level LRU cache using `pd.util.hash_pandas_object(df).sum()` as a robust key to prevent collisions while persisting across instances.

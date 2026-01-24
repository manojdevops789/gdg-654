## 2024-05-22 - [High Cost of Model Re-training]
**Learning:** The `HighPrecisionForecaster` was training a new LSTM model on every call, leading to seconds of delay. Since the input data (historical stock prices) changes infrequently (daily), this is a prime candidate for caching.
**Action:** Use `pd.util.hash_pandas_object` to create stable cache keys for DataFrames. Always check if "expensive" objects like ML models are being re-created unnecessarily in request lifecycles.

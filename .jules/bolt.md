## 2024-05-23 - HighPrecisionForecaster Re-training Bottleneck
**Learning:** The `HighPrecisionForecaster` was re-training an LSTM model on *every* prediction request, leading to high latency. Caching based on dataframe content hash (`pd.util.hash_pandas_object`) effectively eliminates this for repeated calls.
**Action:** When working with ML models in request paths, always check for caching or model persistence mechanisms. Use content hashing for complex inputs like DataFrames.

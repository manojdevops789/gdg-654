## 2024-05-22 - [AI Model Retraining Bottleneck]
**Learning:** The `HighPrecisionForecaster` in `stock_aura/agent/prediction.py` was retraining the LSTM model from scratch on every call to `train_and_predict`. This caused a ~1s delay per request (CPU intensive).
**Action:** Implemented an LRU cache keyed by (ticker, last_timestamp, parameters) to skip retraining when data hasn't changed. Always check for expensive model training loops in request paths.

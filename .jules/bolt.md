## 2024-05-23 - Repeated Model Training in Desktop App
**Learning:** The `HighPrecisionForecaster` was retraining the LSTM model on every single user request, taking ~1-5s per request. This was a critical bottleneck in the UI responsiveness.
**Action:** Implemented an in-memory LRU cache keyed by the hash of the input DataFrame content. This reduced subsequent calls to near-zero latency. Always check for heavy compute in "hot paths" like UI event handlers.

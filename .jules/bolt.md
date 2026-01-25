## 2025-02-19 - Expensive Model Retraining on Every Request
**Learning:** `HighPrecisionForecaster` was training a new LSTM model (taking seconds) for every single prediction request, even for the same data.
**Action:** Implemented class-level caching keyed by DataFrame hash. Always check if an expensive model can be cached or loaded once instead of retraining per request.

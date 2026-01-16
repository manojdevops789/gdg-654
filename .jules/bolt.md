## 2026-01-16 - [Caching Expensive Forecasts]
**Learning:** `HighPrecisionForecaster` retrains the LSTM model on every call, which is highly inefficient for repeated requests with the same data.
**Action:** Implemented an in-memory cache keyed by input data characteristics (timestamp, value, shape). This reduces subsequent call times from seconds to milliseconds.

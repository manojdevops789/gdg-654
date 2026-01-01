## 2026-01-01 - [HighPrecisionForecaster Caching]
**Learning:** Caching computationally expensive LSTM predictions using input data hashing provides a 1000x speedup for repeated calls. Hashing `df.values.tobytes()` is efficient for numpy-backed DataFrames.
**Action:** Always verify if expensive model training/prediction steps are being repeated on identical data and apply result caching.

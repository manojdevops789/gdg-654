## 2024-05-23 - HighPrecisionForecaster Caching
**Learning:** TensorFlow model training is extremely expensive (~1s+ even for small models) and was running on every request.
**Action:** Implemented caching for `HighPrecisionForecaster.train_and_predict` using DataFrame hashing. Reduced repeated calls to near zero.

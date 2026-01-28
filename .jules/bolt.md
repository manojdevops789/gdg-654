## 2024-05-23 - HighPrecisionForecaster Re-training Bottleneck
**Learning:** The `HighPrecisionForecaster` class (duplicated in `stock_aura` and `backend`) was re-training the LSTM model on every single prediction request, causing massive latency. It also lacked the caching that documentation/memory claimed existed.
**Action:** Always verify "existing" optimizations by reading the source code. Implemented a class-level dictionary cache to store predictions based on input data hash.

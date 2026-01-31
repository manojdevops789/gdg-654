## 2024-05-22 - Missing Caching in Heavy Computation
**Learning:** Even if documentation or memory claims a feature (LRU Caching) exists, verify it in the code. `HighPrecisionForecaster` was re-training the model on every call despite being a "static" class.
**Action:** Always create a reproduction script to measure performance before optimizing. The gap between "should be cached" and "is cached" was 1s vs 0.002s.

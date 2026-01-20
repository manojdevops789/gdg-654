# Bolt's Journal

## 2025-02-14 - Performance Baseline
**Learning:** The project relies on repeated training of LSTM models for every user request, which is a major bottleneck. Caching these predictions is a high-impact, low-risk optimization.
**Action:** Implement caching in `HighPrecisionForecaster`.

## 2025-02-14 - Cache Key Integrity
**Learning:** When caching forecasting results based on time-series data, using only the end timestamp/price is insufficient as different series could theoretically end at the same point.
**Action:** Always include start timestamp/price and length in the cache key for robust uniqueness.

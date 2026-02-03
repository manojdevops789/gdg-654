## 2025-02-23 - Duplicated Core Logic
**Learning:** The `HighPrecisionForecaster` class is duplicated in `stock_aura/agent/prediction.py` and `backend/services/ai_engine.py`. Optimizations applied to one should likely be applied to the other to maintain consistency, though `stock_aura` appears to be the primary desktop application.
**Action:** specific optimizations should be checked against both files. Future refactoring should aim to deduplicate this logic into a shared module.

## 2025-02-23 - Model Training Bottleneck
**Learning:** `HighPrecisionForecaster.train_and_predict` retrains a new LSTM model on every call (~1s latency). This is a critical bottleneck.
**Action:** Implemented LRU caching using `pd.util.hash_pandas_object` for cache keys. This pattern should be used for any other expensive data-dependent computations.

## 2024-05-22 - Duplicated ML Logic & Missing Caching
**Learning:** `HighPrecisionForecaster` was duplicated in `stock_aura/agent/prediction.py` and `backend/services/ai_engine.py`, and both lacked caching. The model was re-trained (5 epochs) on every single prediction request, causing massive latency (~0.5s mocked, likely much more with real TF).
**Action:** Implemented LRU caching using `pd.util.hash_pandas_object` on relevant features. Applied fix to both files to maintain consistency. Always check for duplicated heavy logic in `backend/` vs `app/` structures.

## 2025-05-22 - Code Duplication in Prediction Logic
**Learning:** The `HighPrecisionForecaster` logic is duplicated verbatim in `stock_aura/agent/prediction.py` and `backend/services/ai_engine.py`. This required applying the caching optimization in two places to ensure consistency across the Desktop App and Backend API.
**Action:** When optimizing core logic, always search for duplicate class definitions in both `stock_aura` (desktop) and `backend` (server) directories.

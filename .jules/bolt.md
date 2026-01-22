# Bolt's Journal

## 2025-05-21 - Caching ML Predictions
**Learning:** Mocking heavy ML dependencies (TensorFlow/Scikit-learn) allows verifying architectural optimizations (like caching) even when the actual libraries are missing or too heavy to run in the CI/dev environment.
**Action:** Always create a reproduction script with mocks for heavy operations to prove performance gains before and after optimization.

## 2025-05-21 - Code Duplication
**Learning:** The `HighPrecisionForecaster` class is duplicated in both `stock_aura/agent/prediction.py` and `backend/services/ai_engine.py`. Optimizing one requires remembering to optimize the other.
**Action:** Future refactoring should extract this common logic into a shared library to avoid divergence.

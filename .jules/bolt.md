## 2024-05-23 - Duplicate LSTM Training Logic
**Learning:** The project has duplicate AI logic in backend/services/ai_engine.py and stock_aura/agent/prediction.py. Both were re-training the LSTM model on every request, which is a major performance bottleneck.
**Action:** Implemented a caching layer in both files to reuse prediction results for identical inputs. Future refactoring should merge these into a single shared module.

## 2026-01-18 - Duplicated LSTM Training
**Learning:** The `HighPrecisionForecaster` retrains the LSTM model from scratch on every request, even for identical inputs. This is a massive CPU bottleneck (0.5s+ per call).
**Action:** Implemented an LRU cache keyed by the hash of the input DataFrame values. This reduces repeated calls to near-instant (0.0007s). Always check if expensive ML models are being retrained unnecessarily.

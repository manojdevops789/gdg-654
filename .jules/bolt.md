# Bolt's Journal

## 2026-01-08 - [Redundant LSTM Retraining]
**Learning:** Initializing and training an LSTM model (even for few epochs) takes significant time (seconds). For an interactive agent, doing this on every user query for the same stock is a massive bottleneck.
**Action:** Use a class-level cache keyed by (Ticker, LastDate, LastPrice) to instantly serve predictions for unchanged data. Ensure the cache key is robust enough to distinguish between different stocks (or use ticker symbol).

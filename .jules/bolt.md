## 2024-12-27 - [ML Model Re-training Bottleneck]
**Learning:** Re-training machine learning models (like LSTM) on every request is a massive performance bottleneck. In this case, `train_and_predict` was fitting a model every time, taking ~7-9 seconds per call.
**Action:** Always check if expensive computations (like `model.fit`) depend on inputs that can be cached. Implemented caching using `hash_pandas_object` to uniquely identify input DataFrames, reducing subsequent calls to ~1ms.

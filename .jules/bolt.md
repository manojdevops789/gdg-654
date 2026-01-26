## 2024-05-22 - Concurrency in Cache Eviction
**Learning:** Using `next(iter(dict))` combined with `dict.pop()` for FIFO eviction is not thread-safe and can raise `KeyError` or `RuntimeError` if another thread modifies the dictionary in between.
**Action:** Always wrap cache eviction logic in a `try...except` block or use thread locks when implementing shared caching in concurrent environments (like FastAPI backends).

## 2024-05-22 - Efficient DataFrame Hashing
**Learning:** `pd.util.hash_pandas_object(df)` returns a Series. Converting this to a tuple `tuple(...)` for hashing is slower than `hash(series.values.tobytes())`.
**Action:** Use `.values.tobytes()` for hashing large numpy arrays or pandas series to minimize overhead.

## 2024-05-22 - Thread-Safe Cache Eviction
**Learning:** Naive LRU eviction `pop(next(iter(d)))` causes race conditions in multi-threaded Python apps.
**Action:** Always wrap eviction in `try...except` and use `pop(key, None)` to handle concurrent modifications safely.

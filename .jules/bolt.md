## 2024-05-22 - Python LRU Cache Optimization
**Learning:** Python 3.7+ dictionaries preserve insertion order, enabling simple LRU implementation without `OrderedDict`. Accessing a key doesn't automatically update its position; you must `pop()` and re-insert it to mark it as recently used. Eviction is done via `pop(next(iter(d)))`.
**Action:** Use standard dicts for simple LRU caches, but remember to manually refresh order on access.

## 2024-05-22 - Code Duplication in Architecture
**Learning:** `stock_aura` (desktop) and `backend` (web service) share duplicate core logic files (e.g., `HighPrecisionForecaster`). Optimizations must be applied to both to maintain consistency.
**Action:** Always check for duplicate modules in `backend/` when modifying `stock_aura/`.

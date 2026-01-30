## 2024-05-22 - Stateless Agent Architecture vs Caching
**Learning:** `stock_aura.agent.core.Agent` re-instantiates `HighPrecisionForecaster` on every `analyze` call. This negates instance-level caching. Static/Class-level caching is required for any helper class that is not persistent in the Agent.
**Action:** Check instantiation patterns before applying instance-level `@lru_cache` or `self._cache`.

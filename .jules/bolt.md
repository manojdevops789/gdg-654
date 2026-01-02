## 2025-01-02 - Missing Dependencies in Dev Environment
**Learning:** The development environment lacks standard data science libraries (pandas, numpy, tensorflow). To verify logic that depends on them, full mocking of `sys.modules` and internal classes is necessary.
**Action:** When working on `stock_aura` or ML components, always assume dependencies are missing and write mock-heavy verification scripts instead of trying to run the app directly.

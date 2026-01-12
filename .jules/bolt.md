## 2024-05-22 - Missing ML Dependencies
**Learning:** The environment lacks heavy ML libraries (TensorFlow, Pandas, Scikit-learn), requiring robust mocking for performance testing.
**Action:** When optimizing data-heavy components, always assume dependencies might be missing and write tests that mock the entire data pipeline (including `numpy` array behavior and `pandas` DataFrames) rather than relying on installed packages.

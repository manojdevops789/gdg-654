
import sys
from unittest.mock import MagicMock, patch

# Mock libraries
sys.modules['pandas'] = MagicMock()
sys.modules['numpy'] = MagicMock()
sys.modules['yfinance'] = MagicMock()
sys.modules['sklearn'] = MagicMock()
sys.modules['sklearn.preprocessing'] = MagicMock()
sys.modules['tensorflow'] = MagicMock()
sys.modules['tensorflow.keras.models'] = MagicMock()
sys.modules['tensorflow.keras.layers'] = MagicMock()

# Import after mocking
from stock_aura.agent.prediction import HighPrecisionForecaster

def test_reproduce():
    # Setup mock data
    mock_df = MagicMock()
    mock_df.empty = False
    mock_df.index = [1, 2, 3] # fake dates

    # Mocking columns access for the main data extraction
    # df[features]
    mock_df.__getitem__.return_value = MagicMock()
    mock_df.__getitem__.return_value.values = "fake_data"

    # Mock iloc for last values (used for cache key)
    # df.iloc[-1][['Close', ...]].values
    row_mock = MagicMock()
    subset_mock = MagicMock()
    subset_mock.values = (100, 200, 30, 0.5)
    row_mock.__getitem__.return_value = subset_mock

    mock_df.iloc = MagicMock()
    # When accessing iloc[-1], return row_mock
    mock_df.iloc.__getitem__.return_value = row_mock

    forecaster = HighPrecisionForecaster()

    # Mock Sequential to count fit calls
    with patch('stock_aura.agent.prediction.Sequential') as MockSeq:
        mock_model = MockSeq.return_value

        # Call 1
        print("Calling train_and_predict #1")
        forecaster.train_and_predict(mock_df)

        # Call 2
        print("Calling train_and_predict #2")
        forecaster.train_and_predict(mock_df)

        # Check call count
        fit_call_count = mock_model.fit.call_count
        print(f"Model.fit called {fit_call_count} times")

        if fit_call_count > 1:
            print("ISSUE REPRODUCED: Model retrained unnecessarily.")
        elif fit_call_count == 1:
             print("SUCCESS: Model trained only once!")
        else:
            print(f"Something weird: {fit_call_count}")

if __name__ == "__main__":
    test_reproduce()

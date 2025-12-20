# Stock Aura - Prediction & Analysis Engine
import yfinance as yf
import pandas as pd
import numpy as np
import os

# Data Science imports (lazy loaded to prevent startup lag if not needed immediately)
# tensorflow/keras/sklearn will be imported inside functions or class init if feasible, 
# but for simplicity we'll import top level handling errors.

try:
    from sklearn.preprocessing import MinMaxScaler
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    import tensorflow as tf
    # Suppress TF logs
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
except ImportError:
    print("[WARNING] TensorFlow/Scikit-Learn not found. Forecasting will be disabled.")

class TechnicalAnalyzer:
    @staticmethod
    def calculate_rsi(data, window=14):
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))

    @staticmethod
    def calculate_atr(data, window=14):
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        return true_range.rolling(window=window).mean()

    @staticmethod
    def get_analysis(ticker_symbol):
        """
        Fetches data and returns a dictionary of technical metrics.
        """
        try:
            # Fetch 2 years of data for solid trend analysis
            stock = yf.Ticker(ticker_symbol)
            df = stock.history(period="2y")
            
            if len(df) < 200:
                return {"error": "Not enough historical data (need 200+ days)"}

            # Calculate Indicators
            df['SMA_50'] = df['Close'].rolling(window=50).mean()
            df['SMA_200'] = df['Close'].rolling(window=200).mean()
            df['RSI'] = TechnicalAnalyzer.calculate_rsi(df)
            df['ATR'] = TechnicalAnalyzer.calculate_atr(df)
            
            # Current values
            current_close = df['Close'].iloc[-1]
            prev_close = df['Close'].iloc[-2]
            
            # 1. Trend Analysis
            trend = "Sideways"
            if current_close > df['SMA_200'].iloc[-1]:
                trend = "Bullish" if current_close > df['SMA_50'].iloc[-1] else "Correction in Bull"
            else:
                trend = "Bearish" if current_close < df['SMA_50'].iloc[-1] else "Recovery in Bear"

            # 2. Volatility
            current_atr = df['ATR'].iloc[-1]
            avg_atr = df['ATR'].mean()
            volatility_score = current_atr / avg_atr  # >1.0 means higher than normal
            
            # 3. Volume Anomaly
            avg_vol = df['Volume'].rolling(window=20).mean().iloc[-1]
            vol_ratio = df['Volume'].iloc[-1] / avg_vol

            analysis = {
                "symbol": ticker_symbol,
                "current_price": round(current_close, 2),
                "change_percent": round((current_close - prev_close) / prev_close * 100, 2),
                "trend_status": trend,
                "rsi": round(df['RSI'].iloc[-1], 2),
                "sma_50": round(df['SMA_50'].iloc[-1], 2),
                "sma_200": round(df['SMA_200'].iloc[-1], 2),
                "volatility_ratio": round(volatility_score, 2),
                "volume_ratio": round(vol_ratio, 2),
                "df_ref": df # Keep reference for LSTM
            }
            return analysis
            
        except Exception as e:
            return {"error": str(e)}

class Forecaster:
    def __init__(self):
        pass

    def train_and_predict(self, df, look_back=60, days_ahead=5):
        """
        Trains an LSTM on the provided dataframe and predicts future prices.
        """
        try:
            data = df.filter(['Close']).values
            
            # Scale Data
            scaler = MinMaxScaler(feature_range=(0, 1))
            scaled_data = scaler.fit_transform(data)
            
            # Create training data
            x_train, y_train = [], []
            for i in range(look_back, len(scaled_data)):
                x_train.append(scaled_data[i-look_back:i, 0])
                y_train.append(scaled_data[i, 0])
                
            x_train, y_train = np.array(x_train), np.array(y_train)
            x_train = np.reshape(x_train, (x_train.shape[0], x_train.shape[1], 1))
            
            # Build LSTM Model
            model = Sequential()
            model.add(LSTM(50, return_sequences=True, input_shape=(x_train.shape[1], 1)))
            model.add(LSTM(50, return_sequences=False))
            model.add(Dense(25))
            model.add(Dense(1))
            
            # Compile & Train (Fast training for demo purposes)
            model.compile(optimizer='adam', loss='mean_squared_error')
            
            # We use a small epoch count/batch size for "on-demand" speed vs accuracy trade-off
            model.fit(x_train, y_train, batch_size=32, epochs=2, verbose=0)
            
            # Predict
            predictions = []
            
            # Get last 60 days to start predicting
            curr_seq = scaled_data[-look_back:]
            
            for _ in range(days_ahead):
                # Reshape for query
                seq_reshaped = curr_seq.reshape((1, look_back, 1))
                pred_scaled = model.predict(seq_reshaped, verbose=0)
                
                # Append predicted to sequence for next step
                curr_seq = np.append(curr_seq[1:], pred_scaled)
                
                # Inverse transform
                pred_actual = scaler.inverse_transform(pred_scaled)
                predictions.append(float(pred_actual[0][0]))
                
            return predictions
            
        except Exception as e:
            print(f"[Forecaster Error] {e}")
            return []

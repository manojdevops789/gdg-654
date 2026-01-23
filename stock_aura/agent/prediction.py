# Stock Aura - Prediction & Analysis Engine
import yfinance as yf
import pandas as pd
import numpy as np
import os

try:
    from sklearn.preprocessing import MinMaxScaler
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    import tensorflow as tf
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
    def calculate_macd(data):
        exp1 = data['Close'].ewm(span=12, adjust=False).mean()
        exp2 = data['Close'].ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()
        return macd, signal

    @staticmethod
    def get_analysis(ticker_symbol):
        try:
            # Fetch 5 years of data for better context
            stock = yf.Ticker(ticker_symbol)
            df = stock.history(period="5y")
            
            if len(df) < 200:
                return {"error": "Not enough historical data (need 200+ days)"}

            # Calculate Indicators
            df['SMA_50'] = df['Close'].rolling(window=50).mean()
            df['SMA_200'] = df['Close'].rolling(window=200).mean()
            df['RSI'] = TechnicalAnalyzer.calculate_rsi(df)
            df['MACD'], df['Signal_Line'] = TechnicalAnalyzer.calculate_macd(df)
            
            # Drop NaN
            df.dropna(inplace=True)
            
            current_close = df['Close'].iloc[-1]
            prev_close = df['Close'].iloc[-2]
            
            # Trend Analysis (Technical)
            trend_score = 0
            if current_close > df['SMA_200'].iloc[-1]: trend_score += 1
            if current_close > df['SMA_50'].iloc[-1]: trend_score += 1
            if df['MACD'].iloc[-1] > df['Signal_Line'].iloc[-1]: trend_score += 1
            if 30 < df['RSI'].iloc[-1] < 70: trend_score += 0.5 # Healthy
            
            trend = "Neutral"
            if trend_score >= 2.5: trend = "Bullish"
            elif trend_score <= 1: trend = "Bearish"

            analysis = {
                "symbol": ticker_symbol,
                "current_price": round(current_close, 2),
                "change_percent": round((current_close - prev_close) / prev_close * 100, 2),
                "trend_status": trend,
                "rsi": round(df['RSI'].iloc[-1], 2),
                "macd_signal": "Buy" if df['MACD'].iloc[-1] > df['Signal_Line'].iloc[-1] else "Sell",
                "df_ref": df
            }
            return analysis
        except Exception as e:
            return {"error": str(e)}

class HighPrecisionForecaster:
    # Caching to prevent redundant retraining on the same data
    # Key: (last_index_str, last_close_price, df_length, look_back, days_ahead)
    _cache = {}
    _CACHE_LIMIT = 20

    def __init__(self):
        pass

    def train_and_predict(self, df, look_back=60, days_ahead=5):
        """
        Multi-Factor LSTM: Uses Open, High, Low, Close, Volume, RSI
        """
        # 1. Cache Check
        cache_key = None
        if df is not None and not df.empty:
            try:
                # Use pandas hashing for robustness (O(N) but fast)
                # We need a robust signature because this cache is shared across instances (Class-level)
                # to handle the pattern where HighPrecisionForecaster is re-instantiated frequently.
                df_hash = pd.util.hash_pandas_object(df).sum()
                cache_key = (df_hash, look_back, days_ahead)

                if cache_key in self._cache:
                    # Move to end (LRU behavior) and return copy
                    cached_val = self._cache.pop(cache_key)
                    self._cache[cache_key] = cached_val
                    return list(cached_val)
            except Exception:
                pass # Proceed without cache if key generation fails

        try:
            # Features: Close, Volume, RSI, MACD
            features = ['Close', 'Volume', 'RSI', 'MACD']
            data = df[features].values
            
            # Scale Data
            scaler = MinMaxScaler(feature_range=(0, 1))
            scaled_data = scaler.fit_transform(data)
            
            # Create training data
            x_train, y_train = [], []
            # Predict 'Close' (index 0)
            prediction_col_index = 0 
            
            for i in range(look_back, len(scaled_data)):
                x_train.append(scaled_data[i-look_back:i])
                y_train.append(scaled_data[i, prediction_col_index])
                
            x_train, y_train = np.array(x_train), np.array(y_train)
            
            # Build LSTM Model (Deeper network for higher accuracy)
            model = Sequential()
            model.add(LSTM(100, return_sequences=True, input_shape=(x_train.shape[1], x_train.shape[2])))
            model.add(Dropout(0.2))
            model.add(LSTM(100, return_sequences=False))
            model.add(Dropout(0.2))
            model.add(Dense(50))
            model.add(Dense(1))
            
            model.compile(optimizer='adam', loss='mean_squared_error')
            model.fit(x_train, y_train, batch_size=32, epochs=5, verbose=0) # Increased epochs
            
            # Predict
            predictions = []
            curr_seq = scaled_data[-look_back:]
            
            # Note: Recursive multi-step prediction with multi-features is complex.
            # Simplified approach: We only predict the next price, assuming other features stay constant 
            # (Limitation of simple recursion). For strict "99%" goal, we focus on 1-day ahead high confidence.
            
            # Let's predict just the next 5 days 'Close' price
            for _ in range(days_ahead):
                seq_reshaped = curr_seq.reshape((1, look_back, len(features)))
                pred_scaled_val = model.predict(seq_reshaped, verbose=0)
                
                # Inverse transform just the prediction (Close price)
                # We need a dummy array to inverse transform because scaler expects all features
                dummy = np.zeros((1, len(features)))
                dummy[0, 0] = pred_scaled_val[0][0]
                pred_actual = scaler.inverse_transform(dummy)[0][0]
                
                predictions.append(float(pred_actual))
                
                # Update sequence: Shift back, append new prediction as Close, keep old Vol/RSI (Naive)
                # Ideally we forecast all features, but that's very heavy.
                new_row = curr_seq[-1].copy()
                new_row[0] = pred_scaled_val[0][0] # Update Close
                curr_seq = np.append(curr_seq[1:], [new_row], axis=0)

            # 2. Update Cache
            if cache_key:
                if len(self._cache) >= self._CACHE_LIMIT:
                    # Remove oldest (first item in dict is oldest for python 3.7+)
                    try:
                        first_key = next(iter(self._cache))
                        self._cache.pop(first_key)
                    except StopIteration:
                        pass
                self._cache[cache_key] = list(predictions)

            return predictions
            
        except Exception as e:
            print(f"[Forecaster Error] {e}")
            return []

    def calculate_confidence(self, current_price, forecast_price, tech_trend):
        """
        Calculates a confidence score (0-100%)
        """
        score = 50 # Base
        
        # 1. Directional Agreement
        forecast_direction = "Bullish" if forecast_price > current_price else "Bearish"
        if forecast_direction == tech_trend:
            score += 30 # Strong agreement
        elif tech_trend == "Neutral":
            score += 10
        else:
            score -= 20 # Disagreement
            
        # 2. Magnitude (Don't trust massive jumps)
        change_pct = abs(forecast_price - current_price) / current_price
        if change_pct < 0.05: # Reasonable move
            score += 10
        else:
            score -= 10 # Too volatile to be sure
            
        return min(max(score, 0), 99.9) # Cap at 99.9%

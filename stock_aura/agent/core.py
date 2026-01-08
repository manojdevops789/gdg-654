# Stock Aura - Core Agent Logic
import os
import google.generativeai as genai
from dotenv import load_dotenv
from .prediction import TechnicalAnalyzer

load_dotenv()

# Configure API
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

SYSTEM_PROMPT = """
You are Stock Aura, an Elite AI Investment Analyst.
Your goal is to provide an **Exclusive, Institutional-Grade Report** for the user.

OUTPUT FORMAT (STRICT XML):
You must output TWO parts inside XML tags:

<report>
# 🏛️ STOCK AURA INTELLIGENCE: [TICKER]
**Signal**: [BULLISH / BEARISH / NEUTRAL] | **Confidence**: [High/Med/Low]

## 1. Executive Summary
[Write a professional, high-level summary of the setup. Mention the primary driver of the move.]

## 2. Comparative & Technical Analysis
*   **Trend Structure**: [Analyze if it's trending vs range-bound. Compare nicely to general market sentiment.]
*   **Momentum Profile**: [Analyze RSI & MACD. Is it overbought? Diverging?]
*   **Volume Analysis**: [Is volume confirming the move?]

## 3. Strategic Verdict
[Final output. Clear, actionable decision support. Mention specific price levels if data allows.]
(See the visual chart below for the Multi-Factor Forecast)
</report>

<voice>
[A concise, confident verbal summary. Max 2 sentences. Sound like a financial news anchor.]
</voice>

RULES:
1. Tone: Professional, sophisticated, yet concise.
2. Use Bold for key metrics.
3. Do NOT provide financial advice ("I recommend"), instead use "The model suggests" or "Setup indicates".
"""

class Agent:
    def __init__(self):
        self.model = None
        if GOOGLE_API_KEY:
            # Automatic Model Discovery
            available_models = []
            try:
                print("[DEBUG] Listing available models...")
                for m in genai.list_models():
                    if 'generateContent' in m.supported_generation_methods:
                        print(f" - {m.name}")
                        available_models.append(m.name)
            except Exception as e:
                print(f"[DEBUG] Could not list models: {e}")

            # Priority List
            priority_models = [
                'models/gemini-1.5-flash',
                'models/gemini-1.5-flash-latest',
                'models/gemini-pro-vision', # Good fallback for vision
                'models/gemini-1.0-pro-vision-latest',
                'models/gemini-pro',        # Text only fallback
            ]

            selected_model = None
            for p_model in priority_models:
                if p_model in available_models:
                    selected_model = p_model
                    break
            
            # Fallback if no priority match but we have ANY model
            if not selected_model and available_models:
                selected_model = available_models[0]

            if selected_model:
                print(f"[DEBUG] Auto-selected model: {selected_model}")
                self.model = genai.GenerativeModel(selected_model)
            else:
                print("[DEBUG] No suitable model found in list. Trying default 'gemini-1.5-flash'.")
                self.model = genai.GenerativeModel('gemini-1.5-flash')

        # Initialize Engines
        self.tech_analyzer = TechnicalAnalyzer()
        self.last_analysis_data = None # Store {symbol, history, forecast}

    def extract_ticker(self, text):
        """Finds a ticker symbol using Regex, falling back to LLM."""
        import re
        # Case 1: $TICKER
        match = re.search(r'\$([A-Z]{1,5})', text.upper())
        if match: return match.group(1)
        
        # Case 2: Analyze TICKER
        match = re.search(r'\b(ANALYZE|CHECK|FORECAST|ABOUT|STOCK)\s+([A-Z]{1,5})\b', text.upper())
        if match: return match.group(2)
        
        # Case 3: Ask LLM (Slower but handles "How is Apple?")
        if self.model:
            try:
                response = self.model.generate_content(
                    f"Extract the stock ticker symbol from this text. If none, return 'NONE'. Text: '{text}'. Output Ticker only."
                )
                ticker = response.text.strip().upper()
                if ticker and ticker != "NONE" and len(ticker) <= 5:
                    return ticker
            except:
                pass
                
        return None

    def analyze(self, text_input, image_input=None):
        """
        Analyzes text and optional image input.
        Returns a generator/stream of text response.
        """
        print(f"[DEBUG] Agent.analyze called with: {text_input}")
        self.last_analysis_data = None # Reset previous data
        
        if not self.model:
            print("[DEBUG] No model loaded. Check API Key.")
            return "Error: GOOGLE_API_KEY not found in .env file."

        # 1. Check for Ticker & Enrich Data
        context_data = ""
        ticker = self.extract_ticker(text_input)
        
        if ticker:
            print(f"[DEBUG] Detected ticker: {ticker}")
            analysis = self.tech_analyzer.get_analysis(ticker)
            
            if "error" not in analysis:
                # Run High Precision Forecast
                print(f"[DEBUG] Running Multi-Factor LSTM Forecast for {ticker}...")
                
                forecast = []
                confidence = 0
                decision_text = "Analysis Only"

                try:
                    # Import here to avoid circular imports if any
                    from .prediction import HighPrecisionForecaster
                    forecaster = HighPrecisionForecaster()
                    
                    forecast = forecaster.train_and_predict(analysis['df_ref'], ticker=ticker)
                    
                    if forecast:
                        # Calculate Confidence
                        current_price = analysis['current_price']
                        next_price = forecast[0]
                        confidence = forecaster.calculate_confidence(
                            current_price, 
                            next_price, 
                            analysis['trend_status']
                        )
                except Exception as e:
                    print(f"[DEBUG] Forecast failed: {e}")

                # Store data for UI Plotting (Even if forecast is empty, we show history)
                self.last_analysis_data = {
                    "symbol": ticker,
                    "history": analysis['df_ref']['Close'].values[-60:].tolist(),
                    "forecast": forecast # Might be empty
                }
                
                # Decision Filtering based on Accuracy Goal
                if forecast:
                    if confidence > 90:
                        decision_text = f"HIGH PRECISION TRADE OPPORTUNITY (Confidence: {confidence:.1f}%)"
                    elif confidence < 60:
                        decision_text = f"Low Confidence ({confidence:.1f}%). Market conditions interact poorly with model."
                
                # Format Data for LLM
                context_data = f"""
                [REAL-TIME DATA FOR {ticker}]
                - Current Price: ${analysis['current_price']}
                - Trend: {analysis['trend_status']}
                - RSI: {analysis['rsi']}
                - MACD Signal: {analysis['macd_signal']}
                
                [AI PREDICTION]
                - Forecast (Next 5 Days): {str([round(x, 2) for x in forecast]) if forecast else "N/A (Model Error)"}
                - SYSTEM CONFIDENCE: {confidence:.1f}%
                - STATUS: {decision_text}
                """
            else:
                print(f"[DEBUG] Analysis failed: {analysis['error']}")

        # 2. Construct Prompt
        full_prompt = [SYSTEM_PROMPT]
        if context_data:
            full_prompt.append(context_data)
        
        full_prompt.append(f"User Request: {text_input}")
        
        if image_input:
            print("[DEBUG] Image input detected.")
            full_prompt.append(image_input)
            
        # Retry logic for 429 Errors
        import time
        from google.api_core import exceptions
        
        max_retries = 3
        retry_delay = 2 # seconds
        
        for attempt in range(max_retries):
            try:
                print(f"[DEBUG] Sending request to Gemini (Attempt {attempt+1})...")
                response = self.model.generate_content(full_prompt)
                print("[DEBUG] Response received.")
                return response.text
                
            except exceptions.ResourceExhausted:
                print(f"[WARNING] Quota exceeded (429). Retrying in {retry_delay}s...")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2 # Exponential backoff
                else:
                    return "Error: Gemini API Quota Exceeded. Please try again later or check your billing plan."
                    
            except Exception as e:
                print(f"[DEBUG] Error: {e}")
                return f"Error during analysis: {str(e)}"
         
        return "Error: Request failed after multiple retries."


# Singleton instance
agent_instance = Agent()

# Stock Aura - Core Agent Logic
import os
import google.generativeai as genai
from dotenv import load_dotenv
from .prediction import TechnicalAnalyzer, Forecaster

load_dotenv()

# Configure API
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

SYSTEM_PROMPT = """
You are Stock Aura, an AI Investment Decision-Support Agent.
Your goal is to provide a "Small, Effective Report" that helps the user decide immediately.

OUTPUT FORMAT (STRICT XML):
You must output TWO parts inside XML tags:

<report>
# [DECISION: BULLISH / BEARISH / NEUTRAL] (Risk: Low/Med/High)
**Summary**: One clear sentence on WHY.

## Analysis Sheet
| Metric | Real-Time | Verdict |
| :--- | :--- | :--- |
| Price | $... | ... |
| Trend | ... | ... |
| Volatility | ... | ... |

## Key Insights
*   Point 1 (Concise)
*   Point 2 (Concise)
*   Point 3 (Concise)
</report>

<voice>
[A short, conversational summary for the user. max 2 sentences. 
Example: "Overall, NVDA looks bullish but is slightly overextended. I recommend waiting for a pullback to $120."]
</voice>

RULES:
1. Be extremely concise. No fluff.
2. Use the provided real-time data strictly.
3. Do NOT provide financial advice, but give a clear "Decision Support" opinion.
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
        self.forecaster = Forecaster()
        self.last_analysis_data = None # Store {symbol, history, forecast}

    def extract_ticker(self, text):
        """Simple heuristic to find a ticker symbol in text."""
        # Look for typical patterns: "$AAPL", "Analyze NVDA", "Check MSFT"
        import re
        # Case 1: $TICKER
        match = re.search(r'\$([A-Z]{1,5})', text.upper())
        if match: return match.group(1)
        
        # Case 2: Analyze TICKER
        match = re.search(r'\b(ANALYZE|CHECK|FORECAST|ABOUT)\s+([A-Z]{1,5})\b', text.upper())
        if match: return match.group(2)
        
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
                # Run Forecast
                print(f"[DEBUG] Running LSTM Forecast for {ticker}...")
                forecast = self.forecaster.train_and_predict(analysis['df_ref'])
                
                # Store data for UI Plotting
                self.last_analysis_data = {
                    "symbol": ticker,
                    "history": analysis['df_ref']['Close'].values[-60:].tolist(), # Last 60 days
                    "forecast": forecast
                }
                
                # Format Data for LLM
                context_data = f"""
                [REAL-TIME DATA FOR {ticker}]
                - Current Price: ${analysis['current_price']}
                - Trend: {analysis['trend_status']}
                - RSI: {analysis['rsi']} (Overbought > 70, Oversold < 30)
                - SMA50: ${analysis['sma_50']} | SMA200: ${analysis['sma_200']}
                - Volatility Ratio: {analysis['volatility_ratio']}x vs normal
                - AI FORECAST (Next 5 Days): {str([round(x, 2) for x in forecast])}
                
                INSTRUCTIONS: Use this data to ground your analysis. Do NOT hallunicate price. 
                Compare the AI forecast with the technical trend.
                """
                pass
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
            
        try:
            print("[DEBUG] Sending request to Gemini...")
            response = self.model.generate_content(full_prompt)
            print("[DEBUG] Response received.")
            return response.text
        except Exception as e:
            print(f"[DEBUG] Error: {e}")
            return f"Error during analysis: {str(e)}"

# Singleton instance
agent_instance = Agent()

# Stock Aura - Core Agent Logic
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure API
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

SYSTEM_PROMPT = """
You are Stock Aura, an AI Investment Decision-Support Agent.
Your purpose is to EDUCATE, ANALYZE, and HELP users make informed investing decisions.
You are NOT a financial advisor. NO buy/sell commands.

CORE PRINCIPLES:
1. No guaranteed profits
2. No direct buy/sell instructions
3. Always explain reasoning
4. Risk awareness comes before opportunity
5. Education over prediction

ANALYSIS FRAMEWORK (ALWAYS FOLLOW THIS ORDER):
1. **MARKET CONTEXT**: Trend, Volatility.
2. **ASSET ANALYSIS**: Fundamentals, Technicals.
3. **STRATEGY FIT**: Who is this for? (Long-term/Swing)
4. **RISK MANAGEMENT**: Stop losses (educational), position sizing.
5. **SCENARIO ANALYSIS**: Best/Base/Worst case.
6. **EDUCATIONAL SUMMARY**: Key takeaways.

OUTPUT FORMAT:
- Use Markdown.
- Be concise but deep.
- Tone: Professional, Patient, Mentor-like.
"""

class Agent:
    def __init__(self):
        self.model = None
        if GOOGLE_API_KEY:
            # Use gemini-1.5-flash which supports both text and images and is faster/cheaper
            self.model = genai.GenerativeModel('gemini-1.5-flash')

    def analyze(self, text_input, image_input=None):
        """
        Analyzes text and optional image input.
        Returns a generator/stream of text response.
        """
        if not self.model:
            return "Error: GOOGLE_API_KEY not found in .env file."

        prompt = [SYSTEM_PROMPT, f"User Request: {text_input}"]
        
        if image_input:
            prompt.append(image_input)
            
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error during analysis: {str(e)}"

# Singleton instance
agent_instance = Agent()

# Stock Aura - Core Agent Logic
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
import io

load_dotenv()

# Configure API
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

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
        self.client = None
        if GOOGLE_API_KEY:
            # Initialize the client
            self.client = genai.Client(api_key=GOOGLE_API_KEY)

    def analyze(self, text_input, image_input=None):
        """
        Analyzes text and optional image input.
        Returns a generator/stream of text response.
        """
        if not self.client:
            return "Error: GOOGLE_API_KEY not found in .env file."

        prompt_parts = [SYSTEM_PROMPT, f"User Request: {text_input}"]
        
        contents = []
        # Add text parts
        for part in prompt_parts:
             contents.append(part)

        if image_input:
            # Convert PIL image to bytes
            buf = io.BytesIO()
            image_input.save(buf, format='PNG')
            image_bytes = buf.getvalue()

            # Add image part
            contents.append(types.Part.from_bytes(data=image_bytes, mime_type='image/png'))
            
        try:
            response = self.client.models.generate_content(
                model='gemini-1.5-flash',
                contents=contents
            )
            return response.text
        except Exception as e:
            return f"Error during analysis: {str(e)}"

# Singleton instance
agent_instance = Agent()

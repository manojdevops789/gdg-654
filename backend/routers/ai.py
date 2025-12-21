from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.ai_engine import TechnicalAnalyzer, ai_engine
import asyncio

router = APIRouter(prefix="/ai", tags=["AI Analysis"])

class AnalysisRequest(BaseModel):
    symbol: str

@router.post("/analyze")
async def analyze_stock(req: AnalysisRequest):
    """
    Performs full technical, sentiment, and LSTM forecast.
    Running in a separate thread/executor is recommended for heavy ML loads, 
    but for this scale, async function is OK.
    """
    ticker = req.symbol.upper()
    try:
        # Run blocking analysis in a threadpool to keep API responsive
        loop = asyncio.get_event_loop()
        
        # 1. Technical Analysis
        analysis = await loop.run_in_executor(None, TechnicalAnalyzer.get_analysis, ticker)
        
        if "error" in analysis:
            raise HTTPException(status_code=400, detail=analysis["error"])
            
        # 2. LSTM Forecast
        # We need the DF from analysis, but can't pass DF to executor easily if large.
        # But get_analysis returns dict with small DF.
        df_ref = analysis.get("df_ref")
        
        if df_ref is not None:
             forecast = await loop.run_in_executor(None, ai_engine.train_and_predict, df_ref)
             
             current_price = analysis['current_price']
             next_price = forecast[0] if forecast else current_price
             
             confidence = ai_engine.calculate_confidence(
                 current_price, 
                 next_price, 
                 analysis['trend_status']
             )
             
             # Format response (remove DF before sending JSON)
             del analysis["df_ref"]
             
             return {
                 "technical": analysis,
                 "forecast": forecast,
                 "confidence": confidence,
                 "recommendation": "BUY" if confidence > 80 and next_price > current_price else ("SELL" if confidence > 80 and next_price < current_price else "HOLD")
             }
        
        return {"error": "Analysis failed"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

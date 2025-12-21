from fastapi import APIRouter
from pydantic import BaseModel
from database import db_manager

router = APIRouter(prefix="/user", tags=["User Data"])

class DecisionItem(BaseModel):
    symbol: str
    action: str
    price: float
    confidence: float
    timestamp: str

@router.post("/sync/{username}")
def sync_decision(username: str, decision: DecisionItem):
    # Simple sync endpoint
    db_manager.add_history_item(username, decision.dict())
    return {"status": "synced"}

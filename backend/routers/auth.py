from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from database import db_manager
from passlib.context import CryptContext

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Models
class UserAuth(BaseModel):
    username: str
    password: str
    email: Optional[str] = None

class EmailSchema(BaseModel):
    email: str

class ResetRequest(BaseModel):
    email: str

class ResetVerify(BaseModel):
    email: str
    otp: str
    new_password: str

# Helpers
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

# Routes
@router.post("/register", status_code=201)
def register(user: UserAuth):
    existing_user = db_manager.get_user(user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Prioritize explicit email field, fallback to username check
    email = user.email if user.email else (user.username if "@" in user.username else None)
    
    hashed_pw = get_password_hash(user.password)
    user_id = db_manager.create_user(user.username, hashed_pw, email=email)
    
    if not user_id:
        raise HTTPException(status_code=500, detail="Failed to create user")
        
    return {"message": "User created successfully", "user_id": user_id}

@router.post("/login")
def login(user: UserAuth):
    db_user = db_manager.get_user(user.username)
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
        
    if not verify_password(user.password, db_user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid username or password")
        
    return {"message": "Login successful", "username": user.username}

@router.post("/forgot-password")
async def forgot_password(req: ResetRequest):
    import random
    from services.email_service import email_service
    
    # Generate 6 digit OTP
    otp = str(random.randint(100000, 999999))
    
    # Save to DB
    success = db_manager.save_otp(req.email, otp)
    
    if success:
        try:
            # SEND REAL EMAIL
            await email_service.send_otp(req.email, otp)
            return {"message": "OTP sent to your email!"}
        except Exception as e:
            print(f"Email Error: {e}")
            # Fallback to mock if config missing (dev mode)
            print(f"OTP (Fallback): {otp}") 
            return {"message": "OTP sent (Console Fallback - Check Config)"}
    else:
        raise HTTPException(status_code=400, detail="Email not found or DB error")

@router.post("/reset-password")
def reset_password(req: ResetVerify):
    if db_manager.verify_otp(req.email, req.otp):
        new_hashed = get_password_hash(req.new_password)
        db_manager.update_password(req.email, new_hashed)
        return {"message": "Password updated successfully"}
    else:
        raise HTTPException(status_code=400, detail="Invalid OTP")

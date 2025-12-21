from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import db_manager
from routers import auth, user, ai
import uvicorn

# App Lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        db_manager.connect()
    except Exception:
        print("Starting without DB connection (Check .env)")
    yield
    # Shutdown
    if db_manager.client:
        db_manager.client.close()

app = FastAPI(title="Stock Aura Backend API Gateway", lifespan=lifespan)

from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Microservice Routers
# Auth Router (Mount at root for backward compatibility with existing Desktop App)
app.include_router(auth.router) 
# User Router (Mount at root for path compatibility, though /user prefix might be cleaner in future)
app.include_router(user.router)
# AI Router
app.include_router(ai.router)

@app.get("/")
def read_root():
    return {"status": "Stock Aura Microservices Gateway Running"}

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)

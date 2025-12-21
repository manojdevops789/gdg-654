import os
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv
import logging

load_dotenv()

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.uri = os.getenv("MONGODB_URI")
        self.client = None
        self.db = None
        self.users = None
        
        if not self.uri:
            logger.warning("MONGODB_URI not found in environment variables.")

    def connect(self):
        try:
            if not self.uri:
                raise ValueError("Missing MONGODB_URI")

            # Create a new client and connect to the server
            self.client = MongoClient(self.uri, server_api=ServerApi('1'))
            
            # Send a ping to confirm a successful connection
            self.client.admin.command('ping')
            logger.info("Successfully connected to MongoDB!")
            
            self.db = self.client['stock_aura_db']
            self.users = self.db['users']
            
            # Create Index for unique usernames
            self.users.create_index("username", unique=True)
            
            
        except Exception as e:
            logger.error(f"MongoDB Connection Failed: {e}")
            raise e

    def get_user(self, username):
        if self.users is None:
             logger.error("Database not connected")
             return None
        return self.users.find_one({"username": username})

    def create_user(self, username, password_hash, email=None):
        if self.users is None:
             logger.error("Database not connected")
             return None
        try:
            user_data = {
                "username": username,
                "password_hash": password_hash,
                "history": [] # Stores past decisions
            }
            if email:
                user_data["email"] = email
                
            result = self.users.insert_one(user_data)
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None

    def save_otp(self, email, otp):
        """Saves an OTP with an expiry time (mock: just saves to DB)"""
        if self.users is None: return False
        try:
            # Upsert OTP (or just update the user doc with an OTP field)
            # For simplicity, we find the user by email and set the OTP
            self.users.update_one(
                {"email": email},
                {"$set": {"otp": otp}}
            )
            return True
        except Exception as e:
            logger.error(f"Error saving OTP: {e}")
            return False

    def verify_otp(self, email, otp):
        """Verifies if the OTP matches"""
        if self.users is None: return False
        user = self.users.find_one({"email": email, "otp": otp})
        if user:
            # Clear OTP after successful verification (optional, or keep for reset step)
            return True
        return False
    
    def update_password(self, email, new_password_hash):
        if self.users is None: return False
        self.users.update_one(
            {"email": email},
            {"$set": {"password_hash": new_password_hash, "otp": None}} # Clear OTP
        )
        return True

    def add_history_item(self, username, item):
        if self.users is None:
             logger.error("Database not connected")
             return
        self.users.update_one(
            {"username": username},
            {"$push": {"history": item}}
        )

# Singleton
db_manager = DatabaseManager()

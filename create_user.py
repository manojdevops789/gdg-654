from pymongo import MongoClient
from passlib.context import CryptContext
import os

print("Creating Test User...")

# 1. Connect to DB
uri = "mongodb://localhost:27017/"
client = MongoClient(uri)
db = client['stock_aura_db']
users = db['users']

# 2. Setup Password Hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

username = "admin"
password = "admin"
hashed_pw = pwd_context.hash(password)

# 3. Insert User
try:
    if users.find_one({"username": username}):
        print(f"User '{username}' already exists. Updating password...")
        users.update_one({"username": username}, {"$set": {"password_hash": hashed_pw}})
    else:
        users.insert_one({
            "username": username,
            "password_hash": hashed_pw,
            "history": []
        })
        print(f"User '{username}' created successfully!")
        
    print(f"\nLogin Credentials:\nUsername: {username}\nPassword: {password}")
except Exception as e:
    print(f"Error: {e}")

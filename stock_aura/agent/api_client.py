import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Default to localhost for now, can be changed to cloud URL later
API_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

class ApiClient:
    def __init__(self):
        self.session = requests.Session()
        self.user = None

    def login(self, username, password):
        try:
            response = self.session.post(f"{API_URL}/auth/login", json={
                "username": username, 
                "password": password
            })
            if response.status_code == 200:
                self.user = response.json()
                return True, "Login successful"
            else:
                return False, response.json().get("detail", "Login failed")
        except Exception as e:
            return False, f"Connection error: {str(e)}"

    def register(self, username, password, email=None):
        try:
            payload = {
                "username": username,
                "password": password
            }
            if email:
                payload["email"] = email
                
            response = self.session.post(f"{API_URL}/auth/register", json=payload)
            if response.status_code == 201:
                return True, "Registration successful. Please login."
            else:
                return False, response.json().get("detail", "Registration failed")
        except Exception as e:
            return False, f"Connection error: {str(e)}"

    def forgot_password(self, email):
        try:
            response = self.session.post(f"{API_URL}/auth/forgot-password", json={"email": email})
            if response.status_code == 200:
                return True, "OTP sent to email"
            else:
                return False, response.json().get("detail", "Request failed")
        except Exception as e:
            return False, str(e)

    def reset_password(self, email, otp, new_password):
        try:
            response = self.session.post(f"{API_URL}/auth/reset-password", json={
                "email": email,
                "otp": otp,
                "new_password": new_password
            })
            if response.status_code == 200:
                return True, "Password updated"
            else:
                return False, response.json().get("detail", "Reset failed")
        except Exception as e:
            return False, str(e)

    def sync_decision(self, decision_data):
        if not self.user: return False
        try:
            self.session.post(
                f"{API_URL}/sync/{self.user['username']}", 
                json=decision_data
            )
            return True
        except:
            return False

# Global Instance
api = ApiClient()

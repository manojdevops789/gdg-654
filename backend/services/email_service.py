from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from pydantic import EmailStr
from starlette.responses import JSONResponse
import os
from dotenv import load_dotenv

load_dotenv()

class EmailService:
    def __init__(self):
        self.conf = ConnectionConfig(
            MAIL_USERNAME = os.getenv("MAIL_USERNAME"),
            MAIL_PASSWORD = os.getenv("MAIL_PASSWORD"),
            MAIL_FROM = os.getenv("MAIL_FROM", os.getenv("MAIL_USERNAME")),
            MAIL_PORT = 587,
            MAIL_SERVER = "smtp.gmail.com",
            MAIL_STARTTLS = True,
            MAIL_SSL_TLS = False,
            USE_CREDENTIALS = True,
            VALIDATE_CERTS = True
        )
        self.fm = FastMail(self.conf)

    async def send_otp(self, email: EmailStr, otp: str):
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f4f4f4;">
                <div style="max-width: 600px; margin: auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h2 style="color: #333;">Password Reset Request</h2>
                    <p style="font-size: 16px; color: #555;">You requested to reset your Stock Aura password.</p>
                    <div style="background: #e0e7ff; padding: 15px; border-radius: 5px; text-align: center; margin: 20px 0;">
                        <span style="font-size: 24px; font-weight: bold; color: #4338ca; letter-spacing: 5px;">{otp}</span>
                    </div>
                    <p style="font-size: 14px; color: #888;">If you did not request this, please ignore this email.</p>
                </div>
            </body>
        </html>
        """

        message = MessageSchema(
            subject="Stock Aura - Password Reset OTP",
            recipients=[email],
            body=html,
            subtype=MessageType.html
        )

        await self.fm.send_message(message)
        return True

email_service = EmailService()

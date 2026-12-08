from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from typing import List
from backend.settings import settings


conf = ConnectionConfig(
    MAIL_USERNAME = settings.MAIL_USERNAME,
    MAIL_PASSWORD = settings.MAIL_PASSWORD,
    MAIL_FROM = settings.MAIL_FROM,
    MAIL_PORT = 587,
    MAIL_SERVER = "smtp.gmail.com",
    MAIL_FROM_NAME="NexaATS | AI Resume Intelligence",
    MAIL_STARTTLS = True,
    MAIL_SSL_TLS = False,
    USE_CREDENTIALS = True,
    VALIDATE_CERTS = True
)


async def send_mail(emails:List[str], user_name:str):
    html = f""" <html>
            <body>
                <p>Hi {user_name},</p>
                <p>
                    Thank you for registering with 
                    <strong>NexaATS – AI Resume Intelligence!</strong>
                </p>
                <p>
                    Your registration was successful. We're excited 
                    to have you on board.
                </p>
                <p>
                    Welcome to NexaATS! 🚀
                </p>
                <p>
                    Best Regards,<br>
                    Team NexaATS
                </p>
            </body>
        </html>
        """
    message = MessageSchema(
        subject="Registration Confirmation",
        recipients=emails,
        body=html,
        subtype=MessageType.html)

    fm = FastMail(conf)
    await fm.send_message(message)
    return {"message": "email has been sent"}
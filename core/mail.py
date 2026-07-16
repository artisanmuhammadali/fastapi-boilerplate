from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from .env import env
from .logger import logger

conf = ConnectionConfig(
    MAIL_USERNAME=env.MAIL_USERNAME,
    MAIL_PASSWORD=env.MAIL_PASSWORD,
    MAIL_FROM=env.MAIL_FROM,
    MAIL_PORT=465,
    MAIL_SERVER=env.MAIL_SERVER,
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=True,
    USE_CREDENTIALS=True,
)


class Mail:

    @staticmethod
    async def send_reset_password_email(email: str, reset_url: str):
        try:
            message = MessageSchema(
                subject="Reset Your Password",
                recipients=[email],
                body=f"""
                <h2>Password Reset Request</h2>

                <p>You requested to reset your password.</p>

                <p>
                    <a href="{reset_url}">
                        Reset Password
                    </a>
                </p>

                <p>This link will expire in 30 minutes.</p>

                <p>If you didn't request this, you can safely ignore this email.</p>
                """,
                subtype="html",
            )

            fm = FastMail(conf)
            await fm.send_message(message)
            
        except Exception as e:
            logger.error(f"Error occurred while sending reset password email: {e}")

    @staticmethod
    async def send_welcome_email(name: str, email: str, password: str):
        try:
            message = MessageSchema(
                subject="Your Account Has Been Created",
                recipients=[email],
                body=f"""
                <h2>Welcome, {name}!</h2>

                <p>Your account has been created successfully.</p>

                <p>Please use the following credentials to sign in:</p>

                <p><strong>Email:</strong> {email}</p>
                <p><strong>Temporary Password:</strong> {password}</p>

                <p style="margin: 30px 0;">
                    <a href="{env.FRONTEND_URL}"
                    style="
                        display: inline-block;
                        padding: 12px 24px;
                        background-color: #2563eb;
                        color: #ffffff;
                        text-decoration: none;
                        border-radius: 6px;
                        font-weight: bold;
                    ">
                        Login
                    </a>
                </p>

                <p>For security reasons, please change your password after your first login.</p>

                <p>If you have any questions, please contact your administrator.</p>
                """,
                subtype="html",
            )

            fm = FastMail(conf)
            await fm.send_message(message)
        except Exception as e:
            logger.error(f"Error occurred while sending reset password email: {e}")
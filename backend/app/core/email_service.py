import asyncio
import smtplib
from email.message import EmailMessage

from app.core.config import get_settings


def _send_email(to_email: str, subject: str, body: str) -> None:
    settings = get_settings()

    if not settings.smtp_username or not settings.smtp_password:
        raise RuntimeError("Email SMTP credentials are not configured")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = (
        f"{settings.smtp_from_name} <{settings.smtp_from_email or settings.smtp_username}>"
    )
    message["To"] = to_email
    message.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as server:
        server.starttls()
        server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(message)


async def send_email(to_email: str, subject: str, body: str) -> None:
    await asyncio.to_thread(_send_email, to_email, subject, body)


async def send_code_email(to_email: str, code: str, purpose: str) -> None:
    if purpose == "registration":
        subject = "Verify your EFConnect email"
        action = "verify your email address"
    else:
        subject = "Your EFConnect password reset code"
        action = "reset your password"

    body = (
        f"Your EFConnect code is: {code}\n\n"
        f"Enter this code in EFConnect to {action}.\n"
        "This code expires in 10 minutes and can only be used once.\n\n"
        "If you did not request this code, you can ignore this email."
    )

    await send_email(to_email, subject, body)

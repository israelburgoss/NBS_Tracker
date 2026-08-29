import os
import smtplib
import ssl
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


def send_email(subject, body):
    origen = os.getenv("EMAIL_ORIGEN")
    app_pass = os.getenv("GMAIL_APP_PASSWORD")
    destino = os.getenv("EMAIL_DESTINO", "")
    destinos = [d.strip() for d in destino.split(",") if d.strip()]
    if not destinos or not origen or not app_pass:
        print("⚠ Faltan datos de correo en .env (EMAIL_ORIGEN / GMAIL_APP_PASSWORD / EMAIL_DESTINO)")
        return False
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = origen
    msg["To"] = ", ".join(destinos)
    msg.set_content(body)
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(origen, app_pass)
        server.send_message(msg)
    return True

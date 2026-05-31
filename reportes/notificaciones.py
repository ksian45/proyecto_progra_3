import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
import pywhatkit as pwk
import datetime

def enviar_correo(destinatario, asunto, mensaje, archivo_adjunto=None, remitente="tucorreo@gmail.com", password="tucontraseña"):
    """
    Envía un correo electrónico con archivo adjunto opcional.
    Para Gmail, debes tener una contraseña de aplicación o activar acceso menos seguro.
    """
    try:
        msg = MIMEMultipart()
        msg['From'] = remitente
        msg['To'] = destinatario
        msg['Subject'] = asunto
        msg.attach(MIMEText(mensaje, 'plain'))

        if archivo_adjunto and os.path.exists(archivo_adjunto):
            with open(archivo_adjunto, 'rb') as adjunto:
                parte = MIMEBase('application', 'octet-stream')
                parte.set_payload(adjunto.read())
                encoders.encode_base64(parte)
                parte.add_header('Content-Disposition', f'attachment; filename={os.path.basename(archivo_adjunto)}')
                msg.attach(parte)

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(remitente, password)
        server.send_message(msg)
        server.quit()
        print("Correo enviado exitosamente")
    except Exception as e:
        print(f"Error al enviar correo: {e}")

def enviar_whatsapp(numero, mensaje):
    """
    Envía mensaje de WhatsApp usando pywhatkit.
    El número debe incluir código de país sin '+' (ej: 502XXXXXXXX).
    Se enviará aproximadamente 1 minuto después de la hora actual.
    """
    try:
        ahora = datetime.datetime.now()
        hora_envio = ahora.hour
        minuto_envio = ahora.minute + 1
        if minuto_envio >= 60:
            minuto_envio -= 60
            hora_envio += 1
        pwk.sendwhatmsg(numero, mensaje, hora_envio, minuto_envio, wait_time=15)
        print("WhatsApp programado exitosamente")
    except Exception as e:
        print(f"No se pudo enviar WhatsApp: {e}")
        # Fallback: abrir enlace wa.me
        try:
            import webbrowser
            webbrowser.open(f"https://wa.me/{numero}?text={mensaje}")
            print("Abriendo enlace wa.me como alternativa")
        except:
            pass
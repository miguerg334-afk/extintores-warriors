import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from supabase import create_client, Client
from dotenv import load_dotenv

# Cargar variables de entorno para desarrollo local
load_dotenv()

# Configuración
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
GMAIL_USER = os.getenv("GMAIL_USER", "extintoreswarrioss@gmail.com")
GMAIL_PASS = os.getenv("GMAIL_APP_PASSWORD")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "extintoreswarrioss@gmail.com")

# Inicializar cliente de Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def enviar_email(destinatario, asunto, cuerpo_html):
    try:
        msg = MIMEMultipart()
        msg['From'] = f"Extintores Warriors <{GMAIL_USER}>"
        msg['To'] = destinatario
        msg['Subject'] = asunto
        msg.attach(MIMEText(cuerpo_html, 'html'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASS)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Error al enviar email a {destinatario}: {e}")
        return False

def notificar_6_meses():
    hoy = datetime.now().date().isoformat()
    res = supabase.table("registros_extintores")\
        .select("*")\
        .eq("notificado_6m", False)\
        .lte("fecha_6_meses", hoy)\
        .execute()
    
    enviados = 0
    for reg in res.data:
        html = f"""
        <div style="font-family: sans-serif; max-width: 600px; border: 1px solid #eee; padding: 20px;">
            <h2 style="color: #d93a1a;">¡Hola {reg['nombre']}!</h2>
            <p>Queremos recordarte que ya han pasado <b>6 meses</b> desde que registraste tu extintor de <b>{reg['libras']}</b>.</p>
            <p>Te quedan 6 meses de vigencia, pero es el momento perfecto para revisar tu <b>kit de carretera</b>:</p>
            <ul>
                <li>Botiquín de primeros auxilios (tijeras, gasas, vendas, etc.).</li>
                <li>Tacos, conos, chaleco reflectivo y herramientas.</li>
            </ul>
            <p>Si necesitas completar tu equipo, ¡llámanos o escríbenos!</p>
            <div style="text-align: center; margin-top: 25px;">
                <a href="https://wa.me/573214867757" style="background: #25D366; color: white; padding: 12px 20px; text-decoration: none; border-radius: 5px;">WhatsApp: 321 486 7757</a>
            </div>
        </div>
        """
        if enviar_email(reg['correo'], "🔍 Revisión preventiva (6 meses) - Extintores Warriors", html):
            supabase.table("registros_extintores").update({"notificado_6m": True}).eq("id", reg['id']).execute()
            enviados += 1
    return enviados

def notificar_12_meses():
    hoy = datetime.now().date().isoformat()
    res = supabase.table("registros_extintores")\
        .select("*")\
        .eq("notificado_12m", False)\
        .lte("fecha_12_meses", hoy)\
        .execute()
    
    enviados = 0
    for reg in res.data:
        # Email Cliente
        html_cli = f"""
        <div style="font-family: sans-serif; max-width: 600px; border: 2px solid #d93a1a; padding: 20px;">
            <h2 style="color: #d93a1a;">🚨 ¡RECARGA REGLAMENTARIA REQUERIDA!</h2>
            <p>Hola <b>{reg['nombre']}</b>, tu extintor de <b>{reg['libras']}</b> ha cumplido 1 año.</p>
            <p>Es vital recargarlo para asegurar su funcionamiento y evitar multas de tránsito.</p>
            <div style="text-align: center; margin-top: 25px;">
                <a href="https://wa.me/573214867757" style="background: #d93a1a; color: white; padding: 12px 20px; text-decoration: none; border-radius: 5px;">AGENDAR RECARGA AHORA</a>
            </div>
        </div>
        """
        # Email Vendedor
        html_vend = f"""
        <h3>🔔 Cliente para recarga anual: {reg['nombre']}</h3>
        <p><b>Capacidad:</b> {reg['libras']}<br>
        <b>Correo:</b> {reg['correo']}<br>
        <b>Teléfono:</b> <span style="font-size: 1.4em; color: #d93a1a;">{reg['telefono']}</span></p>
        """
        if enviar_email(reg['correo'], "⚠️ ¡Vencimiento de Extintor! - Agendar Recarga", html_cli):
            enviar_email(GMAIL_USER, f"🔔 Cliente para recarga anual: {reg['nombre']}", html_vend)
            supabase.table("registros_extintores").update({"notificado_12m": True}).eq("id", reg['id']).execute()
            enviados += 1
    return enviados

def heartbeat():
    res = supabase.table("registros_extintores").select("id", count="exact").execute()
    total = res.count if res.count is not None else 0
    supabase.table("system_healthcheck").update({
        "ultimo_ping": datetime.now().isoformat(),
        "total_registros": total,
        "estado": "OK"
    }).eq("id", 1).execute()
    return total

def main():
    try:
        e6 = notificar_6_meses()
        e12 = notificar_12_meses()
        total_db = heartbeat()
        reporte = f"""
        <h3>✅ Notificador: Verificación Exitosa</h3>
        <p><b>Clientes en DB:</b> {total_db}<br>
        <b>Enviados 6m:</b> {e6}<br>
        <b>Enviados 12m:</b> {e12}</p>
        """
        enviar_email(ADMIN_EMAIL, "🤖 Reporte de Notificador - Warriors", reporte)
    except Exception as e:
        enviar_email(ADMIN_EMAIL, "🚨 ERROR: Notificador Warriors", f"<p>Error: {str(e)}</p>")

if __name__ == "__main__":
    main()

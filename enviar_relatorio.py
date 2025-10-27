import psycopg2
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import ssl # Para conexão segura (TLS)

# =======================================================
# 1. CONFIGURAÇÃO (AJUSTE ESTES VALORES)
# =======================================================

# Configurações do Banco de Dados
DB_NAME = "UTC"
DB_USER = "postgres"
DB_PASS = "12345"
DB_HOST = "localhost"

# Configurações do E-mail (Exemplo Gmail)
EMAIL_SENDER = "alicelhcv@gmail.com"  
# Importante: Use uma Senha de Aplicativo se for Gmail ou Outlook!
EMAIL_PASSWORD = "dvjq swiw fmzu itie"             
SMTP_SERVER = "smtp.gmail.com" 
SMTP_PORT = 587

EMAIL_RECEIVERS = [
    "isabellamstacruz@gmail.com", 
    "francisco.vital@unima.edu.br"              
]
ASSUNTO = "📰 Relatório Climático Diário - UTCs Jornal Local da Gazeta AL"

# =======================================================
# 2. FUNÇÃO PRINCIPAL
# =======================================================

def enviar_relatorio_job():
    html_content = ""
    
    # --- A. Busca do Conteúdo PL/pgSQL ---
    try:
        conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)
        cur = conn.cursor()
        
        # CHAMA A FUNÇÃO PL/pgSQL QUE GERA O HTML (obter_ultimo_relatorio_html)
        cur.execute("SELECT obter_ultimo_relatorio_html();")
        html_content = cur.fetchone()[0]
        
        cur.close()
        conn.close()
        
        print("✅ HTML obtido do PostgreSQL (via PL/pgSQL) com sucesso.")
        
    except (Exception, psycopg2.Error) as error:
        print(f"❌ ERRO ao conectar ou executar PL/pgSQL: {error}")
        return

    # --- B. Envio do E-mail (Substituindo o plmail) ---
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = ASSUNTO
        msg['From'] = EMAIL_SENDER
        msg['To'] = ", ".join(EMAIL_RECEIVERS)
        
        # Anexa o conteúdo HTML gerado pelo PL/pgSQL
        msg.attach(MIMEText(html_content, 'html'))
        
        # Conexão segura ao servidor SMTP
        context = ssl.create_default_context()
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls(context=context)
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, EMAIL_RECEIVERS, msg.as_string())
        
        print(f"✅ Relatório HTML enviado com sucesso para: {', '.join(EMAIL_RECEIVERS)}")
        
    except Exception as e:
        print(f"❌ ERRO ao enviar e-mail (SMTP). Verifique as configurações de EMAIL_SENDER/PASSWORD: {e}")

if __name__ == "__main__":
    enviar_relatorio_job()
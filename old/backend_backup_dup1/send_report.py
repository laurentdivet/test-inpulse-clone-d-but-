import os, smtplib, xlsxwriter
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
from sqlalchemy import func
from db import SessionLocal
from models import Sale

load_dotenv()
EMAIL_HOST=os.getenv("EMAIL_HOST","smtp.gmail.com")
EMAIL_PORT=int(os.getenv("EMAIL_PORT",587))
EMAIL_USER=os.getenv("EMAIL_USER")
EMAIL_PASS=os.getenv("EMAIL_PASS")
EMAIL_TO=os.getenv("EMAIL_TO","destinataire@example.com")

def generate_excel(path="dashboard.xlsx"):
    db = SessionLocal()
    total_sales = db.query(func.sum(Sale.total)).scalar() or 0
    total_orders = db.query(func.count(Sale.id)).scalar() or 0
    db.close()
    wb = xlsxwriter.Workbook(path)
    sh = wb.add_worksheet("KPIs")
    sh.write("A1","KPI"); sh.write("B1","Valeur")
    sh.write("A2","CA Total (€)"); sh.write("B2", total_sales)
    sh.write("A3","Nombre de ventes"); sh.write("B3", total_orders)
    wb.close()
    return path

def send_email_with_attachment(file_path):
    msg = MIMEMultipart()
    msg["From"]=EMAIL_USER; msg["To"]=EMAIL_TO
    msg["Subject"]="📊 Rapport Dashboard DéliceGo"
    with open(file_path,"rb") as f:
        part = MIMEBase("application","octet-stream")
        part.set_payload(f.read()); encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(file_path)}")
        msg.attach(part)
    s=smtplib.SMTP(EMAIL_HOST,EMAIL_PORT); s.starttls()
    s.login(EMAIL_USER,EMAIL_PASS)
    s.sendmail(EMAIL_USER,EMAIL_TO,msg.as_string()); s.quit()

if __name__=="__main__":
    path = generate_excel()
    send_email_with_attachment(path)

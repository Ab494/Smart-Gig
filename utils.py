import smtplib
from email.mime.text import MIMEText
import telegram
import os
from discord_webhook import DiscordWebhook

# Email notification
def send_email(subject, body, email_cfg):
    if not email_cfg.get("from") or not email_cfg.get("password"):
        raise ValueError("Email configuration incomplete.")
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = email_cfg["from"]
    msg["To"] = email_cfg["to"]
    server = smtplib.SMTP(email_cfg.get("smtp_server", "smtp.gmail.com"), email_cfg.get("smtp_port", 587))
    server.starttls()
    server.login(email_cfg["from"], email_cfg["password"])
    server.sendmail(email_cfg["from"], email_cfg["to"], msg.as_string())
    server.quit()

# Telegram notification
def send_telegram(message, tg_cfg):
    try:
        if tg_cfg.get("bot_token") and tg_cfg.get("chat_id"):
            bot = telegram.Bot(token=tg_cfg["bot_token"]) 
            bot.send_message(chat_id=tg_cfg["chat_id"], text=message)
    except Exception as e:
        # don't crash entire flow on telegram errors
        print(f"Telegram error: {e}")

# Discord notification
def send_discord(message, discord_cfg):
    try:
        webhook_url = discord_cfg.get("webhook_url")
        if webhook_url:
            webhook = DiscordWebhook(url=webhook_url, content=message)
            webhook.execute()
    except Exception as e:
        print(f"Discord error: {e}")

# Seen jobs tracking
def load_seen_jobs(file_path):
    if not os.path.exists(file_path):
        return set()
    with open(file_path, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f.readlines() if line.strip())

def save_seen_jobs(file_path, urls):
    # append-only write; accepts iterable of urls
    if not urls:
        return
    with open(file_path, "a", encoding="utf-8") as f:
        for url in urls:
            f.write(url + "\n")

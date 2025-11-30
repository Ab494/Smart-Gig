import tkinter as tk
from tkinter import ttk, messagebox
import json
import threading
import schedule
import time
from job_alert_core import run_all_alerts
from utils import send_email, send_telegram, send_discord
import os

CONFIG_PATH = 'config.json'

# Load config or create defaults
if os.path.exists(CONFIG_PATH):
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        config = json.load(f)
else:
    config = {
        "keywords": ["developer"],
        "sites": ["remoteok", "indeed"],
        "email": {"from":"", "to":"", "password":"", "smtp_server":"smtp.gmail.com", "smtp_port":587},
        "telegram": {"bot_token":"", "chat_id":""},
        "discord": {"webhook_url":""},
        "filters": {"remote_only": True, "job_type": ["full-time", "part-time"]},
        "schedule": {"enabled": False, "interval_min": 60}
    }

root = tk.Tk()
root.title("SmartGigAlert Premium")
root.geometry("700x650")

tabControl = ttk.Notebook(root)
frame_keywords = ttk.Frame(tabControl)
frame_filters = ttk.Frame(tabControl)
frame_notifications = ttk.Frame(tabControl)
frame_scheduler = ttk.Frame(tabControl)

tabControl.add(frame_keywords, text='Keywords & Sites')
tabControl.add(frame_filters, text='Filters')
tabControl.add(frame_notifications, text='Notifications')
tabControl.add(frame_scheduler, text='Scheduler')
tabControl.pack(expand=1, fill="both")

# Keywords & Sites
tk.Label(frame_keywords, text="Keywords (comma-separated):").pack(anchor='w', padx=10, pady=(10,0))
keywords_entry = tk.Entry(frame_keywords, width=80)
keywords_entry.insert(0, ",".join(config.get('keywords', [])))
keywords_entry.pack(padx=10, pady=5)

tk.Label(frame_keywords, text="Select Platforms:").pack(anchor='w', padx=10, pady=(10,0))
platform_vars = {}
for site in ["remoteok", "indeed", "upwork", "fiverr"]:
    var = tk.IntVar(value=1 if site in config.get('sites', []) else 0)
    cb = tk.Checkbutton(frame_keywords, text=site.capitalize(), variable=var)
    cb.pack(anchor='w', padx=20)
    platform_vars[site] = var

# Filters
remote_var = tk.IntVar(value=1 if config.get('filters', {}).get('remote_only') else 0)
chk_remote = tk.Checkbutton(frame_filters, text='Remote Only', variable=remote_var)
chk_remote.pack(anchor='w', padx=10, pady=10)

full_var = tk.IntVar(value=1 if 'full-time' in config.get('filters', {}).get('job_type', []) else 0)
part_var = tk.IntVar(value=1 if 'part-time' in config.get('filters', {}).get('job_type', []) else 0)
chk_full = tk.Checkbutton(frame_filters, text='Full-time', variable=full_var)
chk_part = tk.Checkbutton(frame_filters, text='Part-time', variable=part_var)
chk_full.pack(anchor='w', padx=20)
chk_part.pack(anchor='w', padx=20)

# Notifications
lbl = lambda p, t: (tk.Label(p, text=t).pack(anchor='w', padx=10))
lbl(frame_notifications, 'Email FROM:')
email_from = tk.Entry(frame_notifications, width=60); email_from.insert(0, config.get('email', {}).get('from', '')); email_from.pack(padx=10, pady=2)
lbl(frame_notifications, 'Email TO:')
email_to = tk.Entry(frame_notifications, width=60); email_to.insert(0, config.get('email', {}).get('to', '')); email_to.pack(padx=10, pady=2)
lbl(frame_notifications, 'Email App Password:')
email_pass = tk.Entry(frame_notifications, show='*', width=60); email_pass.insert(0, config.get('email', {}).get('password', '')); email_pass.pack(padx=10, pady=2)

lbl(frame_notifications, 'Telegram Bot Token:')
telegram_token = tk.Entry(frame_notifications, width=60); telegram_token.insert(0, config.get('telegram', {}).get('bot_token', '')); telegram_token.pack(padx=10, pady=2)
lbl(frame_notifications, 'Telegram Chat ID:')
telegram_chat = tk.Entry(frame_notifications, width=60); telegram_chat.insert(0, config.get('telegram', {}).get('chat_id', '')); telegram_chat.pack(padx=10, pady=2)

lbl(frame_notifications, 'Discord Webhook URL:')
discord_webhook_entry = tk.Entry(frame_notifications, width=60); discord_webhook_entry.insert(0, config.get('discord', {}).get('webhook_url', '')); discord_webhook_entry.pack(padx=10, pady=2)

# Scheduler
schedule_enabled_var = tk.IntVar(value=1 if config.get('schedule', {}).get('enabled') else 0)
chk_schedule = tk.Checkbutton(frame_scheduler, text='Enable Automatic Scheduling', variable=schedule_enabled_var)
chk_schedule.pack(anchor='w', padx=10, pady=10)

tk.Label(frame_scheduler, text='Interval (minutes):').pack(anchor='w', padx=10)
interval_entry = tk.Entry(frame_scheduler, width=10); interval_entry.insert(0, str(config.get('schedule', {}).get('interval_min', 60))); interval_entry.pack(padx=10, pady=2)

# Functions
def save_config():
    cfg = {}
    cfg['keywords'] = [k.strip() for k in keywords_entry.get().split(',') if k.strip()]
    cfg['sites'] = [s for s, v in platform_vars.items() if v.get()==1]
    cfg['filters'] = {'remote_only': bool(remote_var.get()), 'job_type': []}
    if full_var.get(): cfg['filters']['job_type'].append('full-time')
    if part_var.get(): cfg['filters']['job_type'].append('part-time')
    cfg['email'] = {'from': email_from.get(), 'to': email_to.get(), 'password': email_pass.get(), 'smtp_server': 'smtp.gmail.com', 'smtp_port': 587}
    cfg['telegram'] = {'bot_token': telegram_token.get(), 'chat_id': telegram_chat.get()}
    cfg['discord'] = {'webhook_url': discord_webhook_entry.get()}
    cfg['schedule'] = {'enabled': bool(schedule_enabled_var.get()), 'interval_min': int(interval_entry.get()) if interval_entry.get().isdigit() else 60}
    with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, indent=4)
    messagebox.showinfo('Saved', 'Configuration saved to config.json')

def run_alerts_thread():
    threading.Thread(target=run_all_alerts, daemon=True).start()

def test_notifications():
    try:
        cfg = {
            'email': {'from': email_from.get(), 'to': email_to.get(), 'password': email_pass.get(), 'smtp_server':'smtp.gmail.com', 'smtp_port':587},
            'telegram': {'bot_token': telegram_token.get(), 'chat_id': telegram_chat.get()},
            'discord': {'webhook_url': discord_webhook_entry.get()}
        }
        send_email('SmartGigAlert Test', 'This is a test email from SmartGigAlert.', cfg['email'])
        send_telegram('SmartGigAlert test message', cfg['telegram'])
        send_discord('SmartGigAlert test message', cfg['discord'])
        messagebox.showinfo('Success', 'Test notifications sent (check your channels).')
    except Exception as e:
        messagebox.showerror('Error', f'Failed to send test notifications:\n{e}')

def scheduler_loop():
    while True:
        schedule.run_pending()
        time.sleep(1)

def setup_schedule():
    schedule.clear()
    # load fresh config from file
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
    else:
        cfg = None
    if cfg and cfg.get('schedule', {}).get('enabled'):
        interval = cfg.get('schedule', {}).get('interval_min', 60)
        schedule.every(interval).minutes.do(run_all_alerts)
        threading.Thread(target=scheduler_loop, daemon=True).start()

# Buttons
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text='Save Settings', command=save_config).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text='Run Alerts Now', command=run_alerts_thread).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text='Test Notifications', command=test_notifications).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text='Setup Scheduler', command=lambda: [save_config(), setup_schedule()]).grid(row=0, column=3, padx=5)

# start scheduler on load if enabled
setup_schedule()

root.mainloop()

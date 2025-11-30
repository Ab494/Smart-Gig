from scrape_functions import scrape_remoteok, scrape_indeed, scrape_upwork, scrape_fiverr
from utils import send_email, send_telegram, send_discord
import json
import os

CONFIG_PATH = "config.json"

def format_job_message(job_list):
    lines = []
    for j in job_list:
        lines.append(f"[{j['site']}] {j['title']} at {j['company']}\n{j['link']}")
    return "\n\n".join(lines)

def run_all_alerts():
    if not os.path.exists(CONFIG_PATH):
        print("config.json not found. Run GUI to create one.")
        return

    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        config = json.load(f)

    keywords = config.get('keywords', [])
    sites = config.get('sites', [])
    filters = config.get('filters', {})

    all_new_jobs = []

    if 'remoteok' in sites:
        all_new_jobs += scrape_remoteok(keywords, filters)
    if 'indeed' in sites:
        all_new_jobs += scrape_indeed(keywords, filters)
    if 'upwork' in sites:
        all_new_jobs += scrape_upwork(keywords, filters)
    if 'fiverr' in sites:
        all_new_jobs += scrape_fiverr(keywords, filters)

    if all_new_jobs:
        body = format_job_message(all_new_jobs)
        subject = f"New Jobs Alert: {', '.join(keywords)}"
        try:
            send_email(subject, body, config.get('email', {}))
        except Exception as e:
            print(f"Email send failed: {e}")
        try:
            send_telegram(body, config.get('telegram', {}))
        except Exception as e:
            print(f"Telegram send failed: {e}")
        try:
            send_discord(body, config.get('discord', {}))
        except Exception as e:
            print(f"Discord send failed: {e}")
        print(f"Sent {len(all_new_jobs)} new job alerts.")
    else:
        print("No new jobs found.")

if __name__ == '__main__':
    run_all_alerts()

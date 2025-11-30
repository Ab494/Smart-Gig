import requests
from bs4 import BeautifulSoup
from utils import load_seen_jobs, save_seen_jobs

SEEN_FILE = "seen_jobs.txt"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

def scrape_remoteok(keywords, filters):
    url = "https://remoteok.com/remote-dev-jobs"
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"RemoteOK request failed: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    seen_jobs = load_seen_jobs(SEEN_FILE)
    new_jobs = []

    for job in soup.find_all("tr", class_="job"):
        title_elem = job.find("h2", itemprop="title")
        company_elem = job.find("h3", itemprop="name")
        link_elem = job.find("a", class_="preventLink")
        remote_tag = job.get("data-remote")
        if title_elem and company_elem and link_elem:
            title = title_elem.text.strip()
            company = company_elem.text.strip()
            href = link_elem.get('href')
            link = "https://remoteok.com" + href if href and href.startswith('/') else href
            if not link or link in seen_jobs:
                continue
            if filters.get("remote_only") and remote_tag != "true":
                continue
            for kw in keywords:
                if kw.lower() in title.lower():
                    new_jobs.append({"title": title, "company": company, "link": link, "site": "RemoteOK"})
                    seen_jobs.add(link)
                    break

    # save only the URLs just found
    save_seen_jobs(SEEN_FILE, [j['link'] for j in new_jobs])
    return new_jobs


def scrape_indeed(keywords, filters):
    seen_jobs = load_seen_jobs(SEEN_FILE)
    new_jobs = []
    for kw in keywords:
        q = kw.replace(' ', '+')
        url = f"https://www.indeed.com/jobs?q={q}"
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            response.raise_for_status()
        except Exception as e:
            print(f"Indeed request failed for {kw}: {e}")
            continue

        soup = BeautifulSoup(response.text, "html.parser")

        for div in soup.find_all("div", class_="job_seen_beacon"):
            title_elem = div.find("h2", class_="jobTitle")
            company_elem = div.find("span", class_="companyName")
            link_elem = div.find("a", href=True)
            if title_elem and company_elem and link_elem:
                title = title_elem.text.strip()
                company = company_elem.text.strip()
                href = link_elem.get('href')
                link = "https://www.indeed.com" + href if href and href.startswith('/') else href
                if not link or link in seen_jobs:
                    continue
                # basic filter: remote-only detection (Indeed sometimes contains remote label)
                if filters.get("remote_only"):
                    # look for 'remote' in job card
                    card_text = div.get_text(separator=" ").lower()
                    if "remote" not in card_text:
                        continue
                new_jobs.append({"title": title, "company": company, "link": link, "site": "Indeed"})
                seen_jobs.add(link)

    save_seen_jobs(SEEN_FILE, [j['link'] for j in new_jobs])
    return new_jobs


def scrape_upwork(keywords, filters):
    # Upwork requires API credentials and OAuth; scraping is blocked
    # To implement: Register an app at https://www.upwork.com/services/api/ and use OAuth
    # Placeholder function returns empty list
    return []


def scrape_fiverr(keywords, filters):
    # Fiverr has anti-bot measures and no public API for gigs
    # Consider using their partner API or RSS if available
    # Placeholder function returns empty list
    return []

# SmartGigAlert Premium

A comprehensive job and gig alert system with a user-friendly GUI, multi-platform job scraping, advanced filters, automated scheduling, and multi-channel notifications (Email, Telegram, Discord).

## Features

- **Job Scraping**: Automatically scrape job listings from supported platforms
- **Intelligent Filtering**: Filter by keywords, remote work, job type (full-time/part-time)
- **Duplicate Prevention**: Tracks seen jobs to avoid duplicate alerts
- **Multi-Channel Notifications**: Send alerts via Email, Telegram, or Discord
- **Graphical User Interface**: Easy configuration through Tkinter-based GUI
- **Automated Scheduling**: Run checks at specified intervals
- **Configurable**: JSON-based configuration for flexibility

## Supported Platforms

- **RemoteOK**: Remote developer jobs (currently active)
- **Indeed**: Job search (scraping blocked, API recommended)
- **Upwork**: Freelance jobs (API required due to anti-bot measures)
- **Fiverr**: Gig listings (API required due to anti-bot measures)

## Requirements

- Python 3.8 or higher
- Dependencies listed in `requirements.txt`

## Installation

1. **Clone or download** the project files to your local machine.

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the application**:
   - Edit `config.json` manually, or
   - Run the GUI: `python job_alert_gui.py`

## Configuration

The `config.json` file contains all settings:

```json
{
  "keywords": ["developer", "engineer", "analyst"],
  "sites": ["remoteok"],
  "email": {
    "from": "your-email@example.com",
    "to": "recipient@example.com",
    "password": "your-app-password",
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587
  },
  "telegram": {
    "bot_token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID"
  },
  "discord": {
    "webhook_url": "YOUR_WEBHOOK_URL"
  },
  "filters": {
    "remote_only": false,
    "job_type": ["full-time", "part-time"]
  },
  "schedule": {
    "enabled": false,
    "interval_min": 60
  }
}
```

### Setting up Notifications

#### Email
- Use Gmail or another SMTP provider
- Enable 2-factor authentication and generate an app password
- Configure SMTP server settings accordingly

#### Telegram
- Create a bot via [@BotFather](https://t.me/botfather)
- Get your bot token
- Start a chat with your bot and send a message
- Use `https://api.telegram.org/bot<TOKEN>/getUpdates` to get chat_id

#### Discord
- Create a webhook in your Discord server settings
- Copy the webhook URL

## Usage

### GUI Mode (Recommended)
```bash
python job_alert_gui.py
```

The GUI allows you to:
- Configure keywords and platforms
- Set up filters
- Configure notifications
- Test notification channels
- Run manual job checks
- Enable/disable scheduling

### Command Line Mode
```bash
python job_alert_core.py
```

This runs a single job check using the current configuration.

## File Structure

```
smartgig/
├── config.json              # Configuration file
├── job_alert_core.py        # Core scraping and notification logic
├── job_alert_gui.py         # GUI application
├── scrape_functions.py      # Platform-specific scraping functions
├── utils.py                 # Utility functions (notifications, seen jobs)
├── requirements.txt         # Python dependencies
├── seen_jobs.txt            # Tracks processed job URLs
└── README.md                # This file
```

## Adding New Platforms

To add support for new job platforms:

1. Add a new function in `scrape_functions.py` following the pattern:
   ```python
   def scrape_newplatform(keywords, filters):
       # Implementation here
       return new_jobs_list
   ```

2. Update `job_alert_core.py` to call the new function

3. Add the platform to the GUI and config options

## Building Executable

To create a standalone executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed job_alert_gui.py --icon=smartgig_icon.ico
```

## Troubleshooting

- **No jobs found**: Check keywords and filters, ensure platforms are accessible
- **Notification failures**: Verify credentials and network connectivity
- **Scraping errors**: Websites may have changed structure; update selectors in `scrape_functions.py`
- **Import errors**: Ensure all dependencies are installed

## API Integration Notes

For platforms requiring APIs:
- **Indeed**: Use their Job Search API
- **Upwork**: Implement OAuth flow with their API
- **Fiverr**: Limited public API; consider partner integrations

## License

This project is open-source. Respect the terms of service of job platforms when scraping.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the system.

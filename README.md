# Laptop Controller

A Telegram bot for controlling and monitoring a Windows laptop. It supports system info, power actions, network checks, file operations, screenshots, clipboard, notes, and more.

## Features
- System and hardware info
- Power controls (shutdown, restart, sleep)
- Network status and speed tests
- File browsing and basic operations
- Clipboard and notifications
- Screenshots and monitor info
- Notes, timers, and URL open
- YouTube download and file conversion helpers

## Requirements
- Windows 10/11
- Python 3.10+
- A Telegram bot token
- ffmpeg and yt-dlp installed and available in PATH

## Setup
1. Install ffmpeg and yt-dlp (or ensure they are already in PATH).

```powershell
winget install --id Gyan.FFmpeg -e
winget install --id yt-dlp.yt-dlp -e
```

2. Create and activate a virtual environment.

PowerShell:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies.

```powershell
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` in the project root.

```
BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
ALLOWED_USER_ID=YOUR_TELEGRAM_USER_ID
# Optional
DOWNLOADS_DIR=C:\Users\You\Downloads
```

## Run
```powershell
python main.py
```

## Notes
- The bot restricts access to `ALLOWED_USER_ID`.
- On startup, it sends a message to the allowed user.
- The [scripts/](scripts/) folder includes helper PowerShell scripts for Windows startup tasks.

## License
MIT

import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in .env file")

_user_id = os.getenv("ALLOWED_USER_ID", "")
if not _user_id:
    raise ValueError("ALLOWED_USER_ID is not set in .env file")
ALLOWED_USER_ID: int = int(_user_id)

DOWNLOADS_DIR: str = os.getenv("DOWNLOADS_DIR", os.path.expanduser("~\\Downloads"))

# Ensure downloads directory exists
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

# Data directory for notes, etc.
DATA_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

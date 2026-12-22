import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

APP_DIR = Path(os.environ["LOCALAPPDATA"]) / "MailDeadlineManager"
APP_DIR.mkdir(parents=True, exist_ok=True)

TOKEN_PATH = APP_DIR / "token.json"
DB_PATH = APP_DIR / "deadlines.db"

CREDENTIALS_PATH = BASE_DIR / "gmail.json"
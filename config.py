import os
from dotenv import load_dotenv

load_dotenv()

# Bot settings
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
ADMIN_IDS = list(map(int, os.getenv("ADMIN_IDS", "123456789").split(",")))

# Groq AI settings
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY_HERE")
GROQ_MODEL = "llama-3.3-70b-versatile"

# Channel settings
CHANNEL_LINK = os.getenv("CHANNEL_LINK", "https://t.me/your_channel")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@your_channel")

# Database — Railway volume /data ga mount qilinadi, aks holda local
import pathlib
_DATA_DIR = pathlib.Path(os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "."))
_DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = str(_DATA_DIR / "azamov_academy.db")

# Academy info
ACADEMY_NAME = "Azamov Academy"
ACADEMY_OWNER = "Azamov Zarifjon"

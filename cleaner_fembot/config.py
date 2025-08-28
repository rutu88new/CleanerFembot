
import os

# Read token from environment for safety
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

# Bot identity
BOT_NAME = os.getenv("BOT_NAME", "Cleaner Fembot")
BOT_USERNAME = os.getenv("BOT_USERNAME", "CleanerFembot")  # used for add-to-group link

# Deletion bounds & performance tuning
MAX_DELETE_PER_CLEAN = int(os.getenv("MAX_DELETE_PER_CLEAN", "1200"))  # reply-based purge cap
MAX_DELETE_PER_CLEANALL = int(os.getenv("MAX_DELETE_PER_CLEANALL", "6000"))  # full wipe cap
CONCURRENCY = int(os.getenv("CONCURRENCY", "12"))  # concurrent delete workers (be polite to API)
DELETE_SLEEP_SECS = float(os.getenv("DELETE_SLEEP_SECS", "0.0"))  # base delay between deletes
ERROR_BACKOFF_SECS = float(os.getenv("ERROR_BACKOFF_SECS", "0.25"))  # small backoff on flood

# Emojis
EMOJI_WAVE = "👋"
EMOJI_BROOM = "🧹"
EMOJI_SHIELD = "🛡️"
EMOJI_ROCKET = "🚀"
EMOJI_WARNING = "⚠️"


import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent

# Load local environment variables, if a .env file exists
load_dotenv(ROOT_DIR / ".env")

# LLM configuration
API_KEY = os.getenv("LLM_API_KEY")
BASE_URL = os.getenv(
    "LLM_BASE_URL",
    "https://openrouter.ai/api/v1"
)
MODEL = os.getenv("LLM_MODEL", "openrouter/free")

if not API_KEY:
    raise ValueError(
        "LLM_API_KEY is missing. "
        "Please configure it in your environment."
    )

MAX_TOOL_ROUNDS = 10

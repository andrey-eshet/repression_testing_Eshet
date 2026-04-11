import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://stage.eshet.com")
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
SEARCH_TIMEOUT = int(os.getenv("SEARCH_TIMEOUT", "60000"))
PAGE_TIMEOUT = int(os.getenv("PAGE_TIMEOUT", "30000"))

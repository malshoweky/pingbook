import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "data", "pingbook.db")

ADMIN_PASSWORD = os.environ.get("PINGBOOK_ADMIN_PASSWORD", "admin123")
API_KEY = os.environ.get("PINGBOOK_API_KEY", "dev-key-change-me")

OPEN_HOUR = 8
CLOSE_HOUR = 22
SLOT_MINUTES = 60
BASE_PRICE_GBP = 12.0
MEMBER_DISCOUNT_PERCENT = 10

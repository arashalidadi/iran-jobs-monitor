"""تنظیمات مرکزی پروژه — همه مقادیر از فایل .env خوانده می‌شوند."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# ---------- دیتابیس ----------
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'data' / 'jobs.db'}")

# ---------- اسکرپر ----------
ENABLED_SITES = [s.strip() for s in os.getenv("ENABLED_SITES", "jobvision").split(",") if s.strip()]
SCRAPE_DELAY = float(os.getenv("SCRAPE_DELAY_SECONDS", "1.5"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "20"))
MAX_PAGES = int(os.getenv("MAX_PAGES", "0"))            # 0 = تا پایان صفحات
JOBVISION_KEYWORD = os.getenv("JOBVISION_KEYWORD", "")  # خالی = همه اگهی‌ها
KNOWN_STOP = int(os.getenv("KNOWN_STOP", "150"))        # توقف افزایشی پس از دیدن این تعداد اگهی تکراری

# ---------- زمان‌بند ----------
SCRAPE_CRON_HOURS = os.getenv("SCRAPE_CRON_HOURS", "6,12,18,22")
TIMEZONE = os.getenv("TIMEZONE", "Asia/Tehran")

# ---------- داشبورد ----------
DASH_HOST = os.getenv("DASH_HOST", "0.0.0.0")
DASH_PORT = int(os.getenv("DASH_PORT", "8050"))
DASH_REFRESH_SECONDS = int(os.getenv("DASH_REFRESH_SECONDS", "300"))

"""اجرای یک‌باره اسکرپ از خط فرمان.

مثال‌ها:
    python -m scripts.scrape_once --site jobvision                    # فقط جدیدترین‌ها (اجرای روزانه)
    python -m scripts.scrape_once --site jobvision --pages 3          # سه صفحه اول
    python -m scripts.scrape_once --site jobvision --backfill         # بک‌فیل کامل از سایت‌مپ (بار اول)
    python -m scripts.scrape_once --site jobvision --backfill --limit 200   # تست بک‌فیل روی ۲۰۰ اگهی
    python -m scripts.scrape_once --site jobvision --backfill --no-details  # بک‌فیل سریع بدون جزئیات
"""
import argparse
import logging

from app.pipeline import run_backfill, run_site
from config import ENABLED_SITES, MAX_PAGES

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")


def main():
    p = argparse.ArgumentParser(description="اسکرپ یک‌باره آگهی‌های شغلی")
    p.add_argument("--site", default=ENABLED_SITES[0], help="نام سایت (پیش‌فرض: jobvision)")
    p.add_argument("--backfill", action="store_true", help="بک‌فیل کامل همه اگهی‌ها از سایت‌مپ")
    p.add_argument("--limit", type=int, default=0, help="حداکثر تعداد اگهی در حالت backfill")
    p.add_argument("--pages", type=int, default=0, help="حداکثر تعداد صفحه (0=تا پایان)")
    p.add_argument("--no-details", action="store_true", help="بدون دریافت جزئیات کامل (سریع‌تر)")
    p.add_argument("--keyword", default="", help="فیلتر کلیدواژه")
    args = p.parse_args()

    if args.backfill:
        stats = run_backfill(args.site, limit=args.limit, fetch_details=not args.no_details)
    else:
        stats = run_site(
            args.site,
            keyword=args.keyword,
            max_pages=args.pages or MAX_PAGES,
            fetch_details=not args.no_details,
        )
    print("نتیجه:", stats)


if __name__ == "__main__":
    main()

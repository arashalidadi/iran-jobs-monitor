"""تکمیل تدریجی جزئیات اگهی‌های اسکلتی (عنوان «؟») — محترمانه و مقاوم.

وقتی بک‌فیل با --no-details اجرا شده، همه اگهی‌ها فقط با شناسه ثبت می‌شوند.
این اسکریپت به‌ترتیب جدیدترین‌ها جزئیات کامل هر اگهی را می‌گیرد و رکورد را غنی می‌کند.
قابل اجرای مکرر: هر بار ادامه می‌دهد تا تمام شود یا به سقف این اجرا برسد.

گام بعدی (۲۰۲۶-۱۲-۲۴): فیلدهای ساخت‌یافتهٔ جدید (۲۵ ستون) با هر جزئیات ذخیره و
پروفایل شرکتِ هر اگهی خودکار در جدول companies ثبت می‌شود.

مثال‌ها:
    python -m scripts.fill_details --site jobvision --max 500   # حداکثر ۵۰۰ اگهی در این اجرا
    python -m scripts.fill_details --site jobvision             # تا اتمام کامل (برای اجرای پس‌زمینه)
"""
import argparse
import logging
import time

import requests
from sqlalchemy import cast, Integer

from app.company_service import upsert_company_from_embedded
from app.database import SessionLocal
from app.models import JobPost
from app.scraper import get_scraper
from config import REQUEST_TIMEOUT, SCRAPE_DELAY

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
log = logging.getLogger("fill_details")

BATCH = 100
MAX_CONSECUTIVE_ERRORS = 10   # احتمال بلاک موقت API → توقف این اجرا


def run(site: str, limit: int = 0) -> dict:
    scraper = get_scraper(site)(delay=SCRAPE_DELAY, timeout=REQUEST_TIMEOUT)
    db = SessionLocal()
    stats = {"done": 0, "expired": 0, "failed": 0}
    consecutive_errors = 0
    try:
        while True:
            if limit and stats["done"] + stats["expired"] + stats["failed"] >= limit:
                break
            skeletons = (
                db.query(JobPost)
                .filter(
                    JobPost.site == site,
                    JobPost.title == "؟",
                    JobPost.is_active.is_(True),
                )
                .order_by(cast(JobPost.source_id, Integer).desc())   # جدیدترین اول
                .limit(BATCH)
                .all()
            )
            if not skeletons:
                log.info("اگهی اسکلتی باقی نمانده است — کار تمام.")
                break
            for job in skeletons:
                if limit and stats["done"] + stats["expired"] + stats["failed"] >= limit:
                    break
                try:
                    detail = scraper.fetch_detail(job.source_id, job.url)
                except ValueError:
                    # پاسخ خالی: اگهی حذف/منقضی شده — رکورد اسکلتی را غیرفعال کن تا دوباره تلاش نشود
                    job.is_active = False
                    job.raw_json = {"fillStatus": "expired"}
                    stats["expired"] += 1
                    consecutive_errors = 0
                    db.commit()
                    scraper._sleep()
                    continue
                except requests.exceptions.HTTPError as exc:
                    status = getattr(getattr(exc, "response", None), "status_code", None)
                    if status == 404:
                        # اگهی بعد از تولید سایت‌مپ حذف شده — قطعی است، خطا حساب نمی‌شود
                        job.is_active = False
                        job.raw_json = {"fillStatus": "deleted"}
                        stats["expired"] += 1
                        consecutive_errors = 0
                        db.commit()
                        scraper._sleep()
                        continue
                    stats["failed"] += 1
                    consecutive_errors += 1
                    log.warning("خطای جزئیات %s/%s (پیاپی=%d): %s", site, job.source_id, consecutive_errors, exc)
                    if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                        log.error("خطاهای پیاپی زیاد — احتمال محدودیت موقت API؛ توقف این اجرا. بعداً دوباره اجرا کنید.")
                        return stats
                    time.sleep(max(scraper.delay * 2, 3))
                    continue
                except Exception as exc:
                    stats["failed"] += 1
                    consecutive_errors += 1
                    log.warning("خطای جزئیات %s/%s (پیاپی=%d): %s", site, job.source_id, consecutive_errors, exc)
                    if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                        log.error("خطاهای پیاپی زیاد — احتمال محدودیت موقت API؛ توقف این اجرا. بعداً دوباره اجرا کنید.")
                        return stats
                    time.sleep(max(scraper.delay * 2, 3))
                    continue
                consecutive_errors = 0
                for field, val in detail.items():
                    if field in ("raw", "company_detail") or val in (None, "", []):
                        continue
                    current = getattr(job, field, None)
                    if current in (None, "", []) or (field == "title" and current == "؟"):
                        setattr(job, field, val)
                job.raw_json = detail.get("raw") or job.raw_json
                # گام بعدی: ثبت پروفایل شرکت از دادهٔ جاسازی‌شدهٔ اگهی (بدون درخواست اضافه)
                comp = detail.get("company_detail")
                if isinstance(comp, dict) and comp.get("id") is not None:
                    try:
                        upsert_company_from_embedded(db, comp)
                    except Exception as exc:
                        log.warning("ثبت شرکت اگهی %s ناکام ماند: %s", job.source_id, exc)
                stats["done"] += 1
                db.commit()
                scraper._sleep()
            db.commit()
    finally:
        db.close()
    log.info("fill_details تمام شد: %s", stats)
    return stats


def main():
    p = argparse.ArgumentParser(description="تکمیل تدریجی جزئیات اگهی‌های اسکلتی")
    p.add_argument("--site", default="jobvision")
    p.add_argument("--max", type=int, default=0, help="حداکثر تعداد در این اجرا (0=تا اتمام)")
    args = p.parse_args()
    stats = run(args.site, limit=args.max)
    print("نتیجه:", stats)


if __name__ == "__main__":
    main()

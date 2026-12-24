"""اسکرپر پس‌زمینهٔ پروفایل کامل شرکت‌ها — از API اختصاصی جاب‌ویژن.

API: GET https://candidateapi.jobvision.ir/api/v1/Company/Details?companyId={id}
(ساختار تأییدشده ۲۰۲۶-۱۲-۲۴ روی شرکت سیناژن #462)

چی می‌دهد که از اگهی‌ها در نمی‌آید:
  استان/شهرِ شرکت، تعداد اگهی فعال و تاریخی، تعداد بازخورد مصاحبه، امتیازهای
  تازه، مزایای شرکت — همان چیزی که ۱۴ ستون Company_* دیتاست قدیمی را کامل می‌کند.

ایمنی و ادب:
  - فقط شرکت‌هایی را می‌گیرد که هنوز scraped_at ندارند → قابل ادامه و idempotent
  - ترتیب: شرکت‌های با اگهیِ مرتبطِ بیشتر اول (بیشترین ارزش برای دیتاست)
  - تأخیر پیش‌فرض ۱.۲ ثانیه بین درخواست‌ها (--delay برای تغییر)
  - خطای HTTP پیاپی ≥ ۱۰ → توقف آرام این اجرا؛ اجرای بعدی ادامه می‌دهد
  - ۴۰۴ قطعی (شرکت حذف‌شده) → علامت‌گذاری می‌شود تا دوباره تلاش نشود

اجرای پس‌زمینه روی سرور:
    docker exec -d jobs-scheduler sh -c "python -m scripts.scrape_companies >> data/company_backfill.log 2>&1"

پایش پیشرفت:
    tail -f data/company_backfill.log     یا  docker logs jobs-scheduler
"""
import argparse
import logging
import time
from datetime import datetime, timezone

import requests
from sqlalchemy import text

from app.company_service import upsert_company_from_api
from app.database import SessionLocal
from app.models import Company
from app.scraper import get_scraper
from config import REQUEST_TIMEOUT

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
log = logging.getLogger("scrape_companies")

MAX_CONSECUTIVE_ERRORS = 10


def pending_companies(db, limit: int = 0) -> list:
    """شناسهٔ شرکت‌های اسکرپ‌نشده، مرتب بر اساس تعداد اگهی مرتبط (نزولی)."""
    sql = text(
        """
        SELECT j.company_id AS cid, COUNT(*) AS n
        FROM job_posts j
        LEFT JOIN companies c ON c.company_id = j.company_id
        WHERE j.company_id IS NOT NULL AND j.company_id > 0
          AND j.site = 'jobvision'
          AND (c.id IS NULL OR c.scraped_at IS NULL)
        GROUP BY j.company_id
        ORDER BY n DESC
        """
    )
    rows = db.execute(sql).fetchall()
    ids = [int(r[0]) for r in rows if r[0] is not None]
    return ids[:limit] if limit else ids


def _mark_not_found(db, cid: int):
    """شرکت حذف‌شده/۴۰۴ قطعی — علامت‌گذاری تا دوباره تلاش نشود."""
    row = db.query(Company).filter(Company.company_id == cid).one_or_none()
    if row is None:
        row = Company(company_id=cid, raw_json={"scrapeStatus": "not_found"})
        db.add(row)
    row.scraped_at = datetime.now(timezone.utc)
    db.commit()


def _backfill_post_properties(db, scraper, cid: int, stats: dict):
    """نشاندن فیلدهای properties اگهی‌های این شرکت روی رکوردهای مربوطه (fill-if-empty).

    Detail API فیلد requiredRelatedExperienceYears را همیشه null می‌دهد؛ مقدار
    واقعی سابقهٔ لازم فقط در properties لیست اگهی‌های شرکت است (تأییدشده ۲۰۲۶-۱۲-۲۴).
    salaryCanBeShown هم اینجا به‌صورت صریح تأیید می‌شود (فقط خالی‌ها).
    """
    try:
        posts = scraper.fetch_company_jobposts(cid)
    except Exception as exc:
        log.warning("لیست اگهی‌های شرکت %s ناکام ماند: %s", cid, exc)
        return
    if not posts:
        return
    exp_rows, sal_rows = [], []
    for jp in posts:
        if not isinstance(jp, dict):
            continue
        sid = str(jp.get("id") or "")
        if not sid:
            continue
        props = jp.get("properties") if isinstance(jp.get("properties"), dict) else {}
        years = props.get("requiredRelatedExperienceYears")
        if isinstance(years, (int, float)) and not isinstance(years, bool):
            exp_rows.append({"sid": sid, "y": int(years), "r": years > 0})
        scb = props.get("salaryCanBeShown")
        if scb is not None:
            sal_rows.append({"sid": sid, "s": bool(scb)})
    try:
        if exp_rows:
            db.execute(
                text(
                    "UPDATE job_posts SET required_experience_years = :y, "
                    "related_experience_industry = :r "
                    "WHERE site = 'jobvision' AND source_id = :sid "
                    "AND required_experience_years IS NULL"
                ),
                exp_rows,
            )
        if sal_rows:
            db.execute(
                text(
                    "UPDATE job_posts SET salary_can_be_shown = :s "
                    "WHERE site = 'jobvision' AND source_id = :sid "
                    "AND salary_can_be_shown IS NULL"
                ),
                sal_rows,
            )
        stats["props_filled"] = stats.get("props_filled", 0) + len(exp_rows) + len(sal_rows)
    except Exception as exc:
        db.rollback()
        log.warning("به‌روزرسانی properties شرکت %s ناکام ماند: %s", cid, exc)


def run(site: str, limit: int = 0, delay: float = 1.2) -> dict:
    scraper = get_scraper(site)(delay=delay, timeout=REQUEST_TIMEOUT)
    db = SessionLocal()
    stats = {"done": 0, "failed": 0, "not_found": 0}
    consecutive_errors = 0
    try:
        ids = pending_companies(db, limit)
        log.info("شرکت‌های در انتظار اسکرپ: %d", len(ids))
        if not ids:
            log.info("همه شرکت‌ها قبلاً اسکرپ شده‌اند — کاری نیست.")
            return stats
        for i, cid in enumerate(ids, 1):
            try:
                data = scraper.fetch_company(cid)
                if data is None:
                    # شرکت نامعتبر/حذف‌شده (مثل id=0) — وضعیت قطعی؛ دیگر تلاش نمی‌کنیم
                    _mark_not_found(db, cid)
                    stats["not_found"] += 1
                    consecutive_errors = 0
                else:
                    upsert_company_from_api(db, data)
                    # گام بعدی: فیلدهای properties اگهی‌های این شرکت (سابقهٔ لازم/حقوق اعلامی)
                    _backfill_post_properties(db, scraper, cid, stats)
                    db.commit()
                    stats["done"] += 1
                    consecutive_errors = 0
            except requests.exceptions.HTTPError as exc:
                status = getattr(getattr(exc, "response", None), "status_code", None)
                if status == 404:
                    # شرکت حذف‌شده — قطعی؛ دیگر تلاش نمی‌کنیم
                    _mark_not_found(db, cid)
                    stats["not_found"] += 1
                    consecutive_errors = 0
                else:
                    stats["failed"] += 1
                    consecutive_errors += 1
                    log.warning("خطای شرکت %s (پیاپی=%d): %s", cid, consecutive_errors, exc)
                    if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                        log.error("خطاهای پیاپی زیاد — احتمال محدودیت موقت؛ این اجرا متوقف شد. بعداً دوباره اجرا کنید.")
                        return stats
                    time.sleep(max(scraper.delay * 2, 3))
                    continue
            except ValueError as exc:
                # پاسخ ردشده/خالی — احتمالاً محدودیت موقت؛ خطای پیاپی حساب می‌شود
                stats["failed"] += 1
                consecutive_errors += 1
                log.warning("پاسخ نامعتبر برای شرکت %s (پیاپی=%d): %s", cid, consecutive_errors, exc)
                if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                    log.error("خطاهای پیاپی زیاد — این اجرا متوقف شد. بعداً دوباره اجرا کنید.")
                    return stats
                time.sleep(max(scraper.delay * 2, 3))
                continue
            except Exception as exc:
                stats["failed"] += 1
                consecutive_errors += 1
                log.warning("خطای ناشناخته برای شرکت %s (پیاپی=%d): %s", cid, consecutive_errors, exc)
                if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                    log.error("خطاهای پیاپی زیاد — این اجرا متوقف شد. بعداً دوباره اجرا کنید.")
                    return stats
                time.sleep(max(scraper.delay * 2, 3))
                continue

            if i % 100 == 0:
                log.info("پیشرفت: %d/%d | %s", i, len(ids), stats)
            scraper._sleep()
    finally:
        db.close()
    log.info("اسکرپ شرکت‌ها تمام شد: %s", stats)
    return stats


def main():
    p = argparse.ArgumentParser(description="اسکرپ پروفایل کامل شرکت‌های جاب‌ویژن")
    p.add_argument("--site", default="jobvision")
    p.add_argument("--max", type=int, default=0, help="حداکثر تعداد در این اجرا (0=تا اتمام)")
    p.add_argument("--delay", type=float, default=1.2, help="تأخیر بین درخواست‌ها (ثانیه)")
    args = p.parse_args()
    stats = run(args.site, limit=args.max, delay=args.delay)
    print("نتیجه:", stats)


if __name__ == "__main__":
    main()

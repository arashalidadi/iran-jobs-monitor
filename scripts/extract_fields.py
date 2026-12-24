"""بک‌فیل محلی فیلدهای ساخت‌یافته + ثبت شرکت‌ها از raw_json موجود.

هیچ درخواست شبکه‌ای ندارد؛ همه‌چیز از JSON خامی که قبلاً در دیتابیس ذخیره شده
استخراج می‌شود. برای «تمام اگهی‌هایی که تا امروز گرفته شده» اجرا می‌شود:
  - ۲۵ ستون ساخت‌یافته را از raw_json استخراج می‌کند (فقط فیلدهای خالی — idempotent)
  - پروفایل شرکتِ جاسازی‌شده در هر اگهی را در جدول companies ثبت می‌کند
    (از این به بعد هم با هر اگهی جدید، pipeline خودش همین کار را می‌کند)

ایمنی:
  - idempotent: اجرای مکرر امن است (فقط خالی‌ها پر می‌شوند)
  - در دسته‌های کوچک commit می‌کند تا با زمان‌بند/داشبورد تداخل نکند (WAL + timeout=30s)
  - اگهی‌های اسکلتی/منقضی (raw_json = {"fillStatus": ...}) به‌طور طبیعی رد می‌شوند

اجرای پس‌زمینه روی سرور:
    docker exec -d jobs-scheduler sh -c "python -m scripts.extract_fields >> data/extract_fields.log 2>&1"
"""
import json
import logging

from app.database import SessionLocal
from app.models import JobPost
from app.scraper.jobvision import extract_extended_fields

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
log = logging.getLogger("extract_fields")

CHUNK = 300   # هر دسته: ۳۰۰ اگهی → commit → نفس کوتاه برای نویسنده‌های دیگر


def _maybe_set(job: JobPost, attr: str, value) -> bool:
    """فقط وقتی فیلد خالی است مقدار می‌گذارد — اجرای مکرر امن."""
    if value in (None, "", []):
        return False
    if getattr(job, attr, None) in (None, "", []):
        setattr(job, attr, value)
        return True
    return False


def run() -> dict:
    db = SessionLocal()
    stats = {"scanned": 0, "updated": 0, "skipped": 0, "companies_added": 0}
    last_id = 0
    seen_companies = set()
    try:
        while True:
            rows = (
                db.query(JobPost)
                .filter(
                    JobPost.site == "jobvision",
                    JobPost.id > last_id,
                    JobPost.raw_json.isnot(None),
                )
                .order_by(JobPost.id)
                .limit(CHUNK)
                .all()
            )
            if not rows:
                break
            for job in rows:
                last_id = job.id
                stats["scanned"] += 1
                raw = job.raw_json
                if not isinstance(raw, dict):
                    try:
                        raw = json.loads(raw)
                    except Exception:
                        stats["skipped"] += 1
                        continue
                if not isinstance(raw, dict) or ("title" not in raw and "company" not in raw):
                    # اسکلت‌های منقضی/حذف‌شده (fillStatus) دادهٔ مفیدی ندارند
                    stats["skipped"] += 1
                    continue

                fields = extract_extended_fields(raw)
                changed = False
                for attr, val in fields.items():
                    if attr == "company_detail":
                        continue
                    if _maybe_set(job, attr, val):
                        changed = True

                comp = fields.get("company_detail")
                if isinstance(comp, dict) and comp.get("id") is not None:
                    cid = comp.get("id")
                    if cid not in seen_companies:
                        from app.company_service import upsert_company_from_embedded
                        try:
                            row = upsert_company_from_embedded(db, comp)
                            if row is not None:
                                seen_companies.add(cid)
                                stats["companies_added"] += 1
                        except Exception as exc:
                            log.warning("ثبت شرکت %s ناکام ماند: %s", cid, exc)

                if changed:
                    stats["updated"] += 1

            db.commit()
            log.info("پیشرفت: تا id=%s | %s", last_id, stats)
        db.commit()
    finally:
        db.close()
    log.info("بک‌فیل فیلدها تمام شد: %s", stats)
    return stats


def main():
    run()


if __name__ == "__main__":
    main()

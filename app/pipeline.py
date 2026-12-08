"""پایپ‌لاین اصلی: اجرای اسکرپ -> تشخیص اگهی جدید -> ذخیره کامل جزئیات -> ثبت لاگ اجرا."""
import hashlib
import logging
from datetime import datetime, timedelta, timezone

from app.database import SessionLocal
from app.models import JobPost, ScrapeRun
from app.scraper import get_scraper
from app.scraper.base import to_float, to_str
from config import KNOWN_STOP, REQUEST_TIMEOUT, SCRAPE_DELAY

log = logging.getLogger(__name__)

BASIC_FIELDS = (
    "url", "title", "company_name", "company_logo_url", "province", "city",
    "job_type", "work_mode", "experience_level", "category",
    "salary_min", "salary_max", "salary_text", "posted_at", "skills",
)

DETAIL_FIELDS = (
    "url", "title", "company_name", "company_logo_url", "province", "city",
    "job_type", "work_mode", "experience_level", "category",
    "salary_min", "salary_max", "salary_text", "description", "skills",
    "posted_at", "deadline",
)

TEXT_FIELDS = {
    "url", "title", "company_name", "company_logo_url", "province", "city",
    "job_type", "work_mode", "experience_level", "category", "salary_text", "description",
}
SALARY_FIELDS = {"salary_min", "salary_max"}
DATE_FIELDS = {"posted_at", "deadline"}


def _clean_field(field: str, value):
    """مقدار هر فیلد را به نوع امن برای دیتابیس تبدیل می‌کند (سنگر دفاعی نهایی)."""
    if value in (None, "", []):
        return None
    if field in TEXT_FIELDS:
        return to_str(value)
    if field in SALARY_FIELDS:
        return to_float(value)
    if field == "skills":
        if isinstance(value, list):
            cleaned = [to_str(v) for v in value]
            cleaned = [s for s in cleaned if s]
            return cleaned or None
        s = to_str(value)
        return [s] if s else None
    return value


def _fake_source_id(site: str, item: dict) -> str:
    key = f"{site}|{item.get('url') or item.get('title')}"
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:16]


def _new_job(site: str, item: dict) -> JobPost:
    data = {k: _clean_field(k, item.get(k)) for k in BASIC_FIELDS}
    return JobPost(site=site, source_id=str(item["source_id"]), is_active=True, **data)


def _apply_detail(job: JobPost, detail: dict):
    """فیلدهای خالی را از جزئیات کامل پر می‌کند و JSON خام را ذخیره می‌کند.

    عنوان «؟» placeholder بک‌فیل است — باید مثل خالی رفتار شود و بازنویسی شود.
    """
    for field in DETAIL_FIELDS:
        val = _clean_field(field, detail.get(field))
        if val in (None, "", []):
            continue
        current = getattr(job, field, None)
        if current in (None, "", []) or (field == "title" and current == "؟"):
            setattr(job, field, val)
    if detail.get("raw") is not None:
        job.raw_json = detail["raw"]


def mark_stale_inactive(db, site: str, days: int = 45):
    """اگهی‌هایی که مدت‌ها دیده نشده‌اند را غیرفعال می‌کند (منقضی)."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    n = (
        db.query(JobPost)
        .filter(JobPost.site == site, JobPost.is_active.is_(True), JobPost.last_seen_at < cutoff)
        .update({"is_active": False})
    )
    if n:
        log.info("%d اگهی قدیمی غیرفعال شد (site=%s)", n, site)


def run_site(site: str, *, keyword: str = "", max_pages: int = 0, fetch_details: bool = True) -> dict:
    """بررسی دوره‌ای یک سایت: صفحات جدیدترین‌ها -> اگهی جدید با جزئیات کامل در دیتابیس."""
    from config import JOBVISION_KEYWORD

    keyword = keyword or (JOBVISION_KEYWORD if site == "jobvision" else "")
    scraper = get_scraper(site)(delay=SCRAPE_DELAY, timeout=REQUEST_TIMEOUT, max_pages=max_pages, keyword=keyword)

    db = SessionLocal()
    run = ScrapeRun(site=site)
    db.add(run)
    db.commit()

    stats = {"pages": 0, "seen": 0, "new": 0, "updated": 0, "details": 0}
    consecutive_known = 0
    try:
        page = 1
        while True:
            items, has_more = scraper.fetch_listings(page)
            stats["pages"] = page
            if not items:
                break
            for item in items:
                sid = str(item.get("source_id") or _fake_source_id(site, item))
                item["source_id"] = sid
                stats["seen"] += 1

                job = db.query(JobPost).filter_by(site=site, source_id=sid).one_or_none()
                if job:
                    job.last_seen_at = datetime.now(timezone.utc)
                    stats["updated"] += 1
                    consecutive_known += 1
                else:
                    job = _new_job(site, item)
                    db.add(job)
                    db.flush()
                    stats["new"] += 1
                    consecutive_known = 0
                    if fetch_details:
                        try:
                            detail = scraper.fetch_detail(sid, item.get("url"))
                            if detail.get("raw") is None:
                                detail["raw"] = item.get("raw")
                            _apply_detail(job, detail)
                            stats["details"] += 1
                        except Exception as exc:
                            log.warning("جزئیات اگهی %s/%s ناکام ماند: %s", site, sid, exc)
                        scraper._sleep()
                db.commit()

            if max_pages and page >= max_pages:
                break
            if not has_more:
                break
            if consecutive_known >= KNOWN_STOP:
                log.info("توقف افزایشی: %d اگهی پشت‌سرهم تکراری بود", consecutive_known)
                break
            page += 1
            scraper._sleep()

        mark_stale_inactive(db, site)
        run.status = "success"
    except Exception as exc:
        db.rollback()
        run.status = "error"
        run.error_message = f"{type(exc).__name__}: {exc}"[:2000]
        log.exception("اجرای اسکرپ سایت %s ناکام ماند", site)
    finally:
        run.pages_scraped = stats["pages"]
        run.seen_count = stats["seen"]
        run.new_count = stats["new"]
        run.updated_count = stats["updated"]
        run.finished_at = datetime.now(timezone.utc)
        db.commit()
        db.close()

    log.info("اجرای %s تمام شد: %s", site, stats)
    return stats


def run_backfill(site: str, *, limit: int = 0, fetch_details: bool = True) -> dict:
    """بک‌فیل کامل همه اگهی‌های فعلی سایت از روی سایت‌مپ + Detail API (فقط بار اول)."""
    scraper = get_scraper(site)(delay=SCRAPE_DELAY, timeout=REQUEST_TIMEOUT, max_pages=0, keyword="")

    db = SessionLocal()
    run = ScrapeRun(site=site)
    db.add(run)
    db.commit()

    stats = {"pages": 0, "seen": 0, "new": 0, "updated": 0, "details": 0}
    try:
        ids = scraper.fetch_sitemap_ids()
        if limit:
            ids = ids[:limit]
        total = len(ids)
        for i, sid in enumerate(ids, start=1):
            stats["seen"] += 1
            job = db.query(JobPost).filter_by(site=site, source_id=sid).one_or_none()
            if job:
                job.last_seen_at = datetime.now(timezone.utc)
                stats["updated"] += 1
            else:
                job = JobPost(
                    site=site,
                    source_id=sid,
                    is_active=True,
                    url=f"{scraper.base_url}/jobs/{sid}",
                    title="؟",
                )
                db.add(job)
                db.flush()
                stats["new"] += 1
                if fetch_details:
                    try:
                        detail = scraper.fetch_detail(sid)
                        _apply_detail(job, detail)
                        stats["details"] += 1
                    except Exception as exc:
                        log.warning("جزئیات اگهی %s ناکام ماند: %s", sid, exc)
                db.commit()
                if fetch_details:
                    scraper._sleep()
            if i % 100 == 0:
                log.info("پیشرفت بک‌فیل: %d/%d (جدید=%d)", i, total, stats["new"])

        run.status = "success"
    except Exception as exc:
        db.rollback()
        run.status = "error"
        run.error_message = f"{type(exc).__name__}: {exc}"[:2000]
        log.exception("بک‌فیل %s ناکام ماند", site)
    finally:
        run.pages_scraped = stats["pages"]
        run.seen_count = stats["seen"]
        run.new_count = stats["new"]
        run.updated_count = stats["updated"]
        run.finished_at = datetime.now(timezone.utc)
        db.commit()
        db.close()

    log.info("بک‌فیل %s تمام شد: %s", site, stats)
    return stats

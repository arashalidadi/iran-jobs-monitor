"""ورود داده‌های قبلی پروژه تحلیل (CSV/XLSX) به دیتابیس.

مثال:
    python -m scripts.import_data --file data/old_jobvision.xlsx --site jobvision

نام ستون‌ها به‌صورت خودکار با نام‌های انگلیسی/فارسی رایج تطبیق داده می‌شود.
"""
import argparse
import hashlib
import logging

import pandas as pd

from app.database import SessionLocal, init_db
from app.models import JobPost
from app.scraper.base import parse_date, parse_salary

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("import")

ALIASES = {
    "title": ["title", "job title", "job_title", "عنوان", "عنوان شغلی", "موقعیت شغلی"],
    "company_name": ["company", "company_name", "company name", "شرکت", "نام شرکت"],
    "city": ["city", "location", "شهر", "موقعیت مکانی", "استان"],
    "job_type": ["job_type", "job type", "نوع همکاری", "نوع قرارداد"],
    "work_mode": ["work_mode", "work mode", "نوع فعالیت"],
    "experience_level": ["experience", "experience_level", "سطح تجربه", "سطح شغلی"],
    "category": ["category", "دسته", "دسته بندی", "دسته‌بندی", "حوزه"],
    "salary_text": ["salary", "salary_text", "حقوق"],
    "skills": ["skills", "skill", "مهارت", "مهارت ها", "مهارت‌ها"],
    "url": ["url", "link", "لینک"],
    "description": ["description", "توضیحات"],
    "posted_at": ["posted_at", "date", "posted", "تاریخ", "تاریخ انتشار"],
}


def map_columns(df: pd.DataFrame) -> dict:
    cols = {str(c).strip().lower(): c for c in df.columns}
    out = {}
    for field, names in ALIASES.items():
        for n in names:
            if n.lower() in cols:
                out[field] = cols[n.lower()]
                break
    return out


def fake_source_id(site: str, title: str, company: str) -> str:
    key = f"{site}|{title}|{company}"
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:16]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True, help="مسیر فایل CSV یا XLSX")
    p.add_argument("--site", default="jobvision")
    p.add_argument("--sheet", default=0)
    args = p.parse_args()

    init_db()
    if args.file.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(args.file, sheet_name=args.sheet)
    else:
        df = pd.read_csv(args.file)
    cols = map_columns(df)
    log.info("ستون‌های شناسایی‌شده: %s", cols)

    added = skipped = 0
    with SessionLocal() as db:
        for _, row in df.iterrows():
            title = str(row.get(cols["title"], "")).strip() if "title" in cols else ""
            if not title:
                skipped += 1
                continue
            company = str(row.get(cols["company_name"], "") or "").strip() or None if "company_name" in cols else None
            url = row.get(cols["url"]) if "url" in cols else None
            url = str(url).strip() if pd.notna(url) else None

            sid = fake_source_id(args.site, title, company or "")
            if db.query(JobPost).filter_by(site=args.site, source_id=sid).one_or_none():
                skipped += 1
                continue

            salary_text = row.get(cols["salary_text"]) if "salary_text" in cols else None
            smin, smax = parse_salary(str(salary_text) if pd.notna(salary_text) else None)

            skills = row.get(cols["skills"]) if "skills" in cols else None
            if pd.notna(skills) and isinstance(skills, str):
                skills = [s.strip() for s in skills.replace("،", ",").split(",") if s.strip()]
            else:
                skills = None

            posted = parse_date(str(row[cols["posted_at"]])) if "posted_at" in cols and pd.notna(row[cols["posted_at"]]) else None

            def cell(field):
                if field in cols and pd.notna(row[cols[field]]):
                    return str(row[cols[field]])
                return None

            job = JobPost(
                site=args.site,
                source_id=sid,
                title=title,
                company_name=company,
                url=url,
                city=cell("city"),
                job_type=cell("job_type"),
                work_mode=cell("work_mode"),
                experience_level=cell("experience_level"),
                category=cell("category"),
                salary_text=str(salary_text) if pd.notna(salary_text) else None,
                salary_min=smin,
                salary_max=smax,
                skills=skills,
                posted_at=posted,
                description=cell("description"),
            )
            db.add(job)
            added += 1
        db.commit()

    print(f"اضافه‌شده: {added} | ردشده (تکراری/بی‌عنوان): {skipped}")


if __name__ == "__main__":
    main()

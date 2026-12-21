"""Seed the DEV-ONLY database with synthetic fixture rows (no network access).

Purpose: the development dashboard needs its tables to exist and needs a few rows so
charts render. It must never touch production data, so every value here is fabricated
and every row is tagged site="fixture".

Run inside the dev container only:
    python -m scripts.seed_dev_fixture
"""
import json
import os
import random
import sys
from datetime import datetime, timedelta, timezone

from config import DATABASE_URL

ALLOWED_PREFIX = "sqlite:////app/data-dev/"


def _guard():
    """Refuse to run against anything that is not the dev-only sqlite path."""
    if os.getenv("DEV_STACK") != "1":
        sys.exit("refusing: DEV_STACK=1 is required (dev compose sets it)")
    if not DATABASE_URL.startswith(ALLOWED_PREFIX):
        sys.exit(f"refusing: DATABASE_URL must start with {ALLOWED_PREFIX!r}, got {DATABASE_URL!r}")


def main():
    _guard()
    from app.database import SessionLocal, init_db
    from app.models import JobPost, ScrapeRun

    init_db()

    companies = ["شرکت نمونه الف", "شرکت نمونه ب", "شرکت نمونه پ", "شرکت آزمون ت"]
    cities = ["تهران", "مشهد", "اصفهان", "شیراز", "تبریز"]
    job_types = ["تمام‌وقت", "پاره‌وقت", "قراردادی"]
    work_modes = ["حضوری", "دورکار", "ترکیبی"]
    levels = ["کارآموز", "جونیر", "میدلول", "سنیور"]
    categories = ["فناوری اطلاعات", "فروش", "مارکتینگ", "پشتیبانی", "مالی"]
    titles = [
        "کارشناس نمونهٔ داده (fixture)",
        "برنامه‌نویس نمونهٔ بک‌اند (fixture)",
        "تحلیلگر نمونهٔ بازار (fixture)",
        "پشتیبان نمونهٔ فنی (fixture)",
    ]

    rng = random.Random(20261221)  # deterministic fixture
    now = datetime.now(timezone.utc)

    with SessionLocal() as db:
        if db.query(JobPost).filter(JobPost.site == "fixture").count():
            print("fixture rows already present; skipping")
            return
        for i in range(24):
            smin = rng.choice([None, 12.0, 18.0, 25.0])
            smax = None if smin is None else smin + rng.choice([5.0, 10.0, 15.0])
            first_seen = now - timedelta(hours=rng.randint(1, 24 * 20))
            db.add(
                JobPost(
                    site="fixture",
                    source_id=f"fixture-{i:03d}",
                    url=None,
                    title=rng.choice(titles),
                    company_name=rng.choice(companies),
                    province="تهران" if rng.random() < 0.5 else None,
                    city=rng.choice(cities),
                    job_type=rng.choice(job_types),
                    work_mode=rng.choice(work_modes),
                    experience_level=rng.choice(levels),
                    category=rng.choice(categories),
                    salary_min=smin,
                    salary_max=smax,
                    salary_text=None if smin is None else f"{smin:.0f} تا {smax:.0f} میلیون تومان (نمونه)",
                    description="متن ساختگی برای آزمون نمایش داشبورد توسعه. هیچ دادهٔ واقعی نیست.",
                    skills=["python", "sql"] if rng.random() < 0.4 else None,
                    posted_at=first_seen - timedelta(hours=rng.randint(0, 72)),
                    is_active=True,
                    first_seen_at=first_seen,
                    last_seen_at=first_seen,
                    raw_json={"fixture": True, "note": "synthetic dev row"},
                )
            )
        db.add(
            ScrapeRun(
                site="fixture",
                started_at=now - timedelta(minutes=5),
                finished_at=now - timedelta(minutes=4),
                new_count=0,
                updated_count=0,
                error_message=None,
                status="success",
            )
        )
        db.commit()
        print("seeded fixture rows:", db.query(JobPost).filter(JobPost.site == "fixture").count())


if __name__ == "__main__":
    main()

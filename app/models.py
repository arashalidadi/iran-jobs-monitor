"""مدل‌های دیتابیس — جدول اگهی‌های شغلی و سابقه اجرای اسکرپر."""
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import JSON, Boolean, DateTime, Float, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class JobPost(Base):
    """یک اگهی شغلی — کلید یکتا (site, source_id) جلوی تکرار را می‌گیرد."""

    __tablename__ = "job_posts"
    __table_args__ = (UniqueConstraint("site", "source_id", name="uq_site_source_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    site: Mapped[str] = mapped_column(String(50), index=True)           # jobvision / jobinja / ...
    source_id: Mapped[str] = mapped_column(String(100), index=True)     # شناسه اگهی در سایت مبدأ
    url: Mapped[Optional[str]] = mapped_column(String(500))

    title: Mapped[str] = mapped_column(String(300), index=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(300), index=True)
    company_logo_url: Mapped[Optional[str]] = mapped_column(String(500))

    province: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), index=True)

    job_type: Mapped[Optional[str]] = mapped_column(String(100), index=True)     # تمام‌وقت / پاره‌وقت / ...
    work_mode: Mapped[Optional[str]] = mapped_column(String(50), index=True)     # حضوری / دورکار / ترکیبی
    experience_level: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    category: Mapped[Optional[str]] = mapped_column(String(200), index=True)

    salary_min: Mapped[Optional[float]] = mapped_column(Float)
    salary_max: Mapped[Optional[float]] = mapped_column(Float)
    salary_text: Mapped[Optional[str]] = mapped_column(String(200))

    description: Mapped[Optional[str]] = mapped_column(Text)
    skills: Mapped[Optional[list]] = mapped_column(JSON)                 # لیست مهارت‌ها

    posted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    raw_json: Mapped[Optional[dict]] = mapped_column(JSON)               # JSON خام سایت برای فیلدهای آینده


class ScrapeRun(Base):
    """سابقه هر اجرای اسکرپر — برای داشبورد و عیب‌یابی."""

    __tablename__ = "scrape_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    site: Mapped[str] = mapped_column(String(50), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="running")   # running / success / error
    pages_scraped: Mapped[int] = mapped_column(default=0)
    seen_count: Mapped[int] = mapped_column(default=0)
    new_count: Mapped[int] = mapped_column(default=0)
    updated_count: Mapped[int] = mapped_column(default=0)
    error_message: Mapped[Optional[str]] = mapped_column(Text)

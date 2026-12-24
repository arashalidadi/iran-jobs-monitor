"""مدل‌های دیتابیس — جدول اگهی‌های شغلی، جدول شرکت‌ها و سابقه اجرای اسکرپر.

گام بعدی (۲۰۲۶-۱۲-۲۴):
  - جدول جدید «companies»: پروفایل کامل هر شرکت (از Detail API اگهی‌ها + API اختصاصی شرکت)
  - ۲۵ ستون ساخت‌یافته جدید روی job_posts برای بازسازی دقیق ۴۳ ستون دیتاست قدیمی
همه تغییرات «افزودنی» هستند و هیچ دادهٔ قبلی تغییر یا حذف نمی‌شود.
"""
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String, Text, UniqueConstraint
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

    # ---------- گام بعدی: فیلدهای ساخت‌یافته از raw_json (برای بازسازی دقیق ۴۳ ستون دیتاست قدیمی) ----------
    gender_fa: Mapped[Optional[str]] = mapped_column(String(60))                  # جنسیت مطلوب اگهی
    industry_fa: Mapped[Optional[str]] = mapped_column(String(100))               # صنعت اگهی (فارسی)
    industry_en: Mapped[Optional[str]] = mapped_column(String(100))               # صنعت اگهی (انگلیسی)
    main_category_fa: Mapped[Optional[str]] = mapped_column(String(200))          # دستهٔ اصلی شغلی (فا)
    secondary_categories_fa: Mapped[Optional[str]] = mapped_column(Text)          # دسته‌های فرعی — با « | » جدا شده
    work_type_en: Mapped[Optional[str]] = mapped_column(String(100))              # نوع همکاری (انگلیسی)
    province_en: Mapped[Optional[str]] = mapped_column(String(100))               # استان (انگلیسی)
    city_en: Mapped[Optional[str]] = mapped_column(String(100))                   # شهر (انگلیسی)
    salary_can_be_shown: Mapped[Optional[bool]] = mapped_column(Boolean)          # آیا حقوق اعلام شده است؟
    required_experience_years: Mapped[Optional[int]] = mapped_column(Integer)     # سابقهٔ کار لازم (سال)
    related_experience_industry: Mapped[Optional[bool]] = mapped_column(Boolean)  # سابقهٔ مرتبط لازم است؟
    work_days: Mapped[Optional[str]] = mapped_column(String(200))                 # روزهای کاری شرکت
    language_skills: Mapped[Optional[str]] = mapped_column(Text)                  # زبان‌ها با سطح — با « | » جدا شده
    software_skills: Mapped[Optional[str]] = mapped_column(Text)                  # نرم‌افزارها با سطح — با « | » جدا شده
    academic_fields: Mapped[Optional[str]] = mapped_column(Text)                  # رشتهٔ تحصیلی (مقطع) — با « | » جدا شده
    benefits_fa: Mapped[Optional[str]] = mapped_column(Text)                      # مزایای اگهی (فارسی)
    benefits_en: Mapped[Optional[str]] = mapped_column(Text)                      # مزایای اگهی (انگلیسی)
    disability_support: Mapped[Optional[bool]] = mapped_column(Boolean)           # مناسب افراد دارای معلولیت
    min_age: Mapped[Optional[int]] = mapped_column(Integer)                       # حداقل سن
    max_age: Mapped[Optional[int]] = mapped_column(Integer)                       # حداکثر سن
    military_service: Mapped[Optional[bool]] = mapped_column(Boolean)             # کارت پایان خدمت لازم است؟
    is_remote: Mapped[Optional[bool]] = mapped_column(Boolean)                    # دورکاری
    is_internship: Mapped[Optional[bool]] = mapped_column(Boolean)                # کارآموزی
    priority_local: Mapped[Optional[bool]] = mapped_column(Boolean)               # اولویت با متقاضی بومی
    company_id: Mapped[Optional[int]] = mapped_column(Integer, index=True)        # شناسهٔ شرکت در جاب‌ویژن → جدول companies

    posted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True)
    deadline: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    raw_json: Mapped[Optional[dict]] = mapped_column(JSON)               # JSON خام سایت برای فیلدهای آینده


class Company(Base):
    """پروفایل کامل یک شرکت — از Detail API اگهی‌ها + API اختصاصی Company/Details.

    هر اگهی با ستون company_id به ردیف همین جدول وصل می‌شود تا ۱۴ ستون Company_*
    دیتاست قدیمی بدون مشتق‌گیری، مستقیم از منبع اصلی سایت پر شوند.
    """

    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(Integer, unique=True, index=True)  # شناسه شرکت در جاب‌ویژن (مثل 462)

    title_fa: Mapped[Optional[str]] = mapped_column(String(300), index=True)
    title_en: Mapped[Optional[str]] = mapped_column(String(300))
    brand_fa: Mapped[Optional[str]] = mapped_column(String(300))
    brand_en: Mapped[Optional[str]] = mapped_column(String(300))

    short_description_fa: Mapped[Optional[str]] = mapped_column(Text)
    short_description_en: Mapped[Optional[str]] = mapped_column(Text)
    description_fa: Mapped[Optional[str]] = mapped_column(Text)
    description_en: Mapped[Optional[str]] = mapped_column(Text)
    products_services_fa: Mapped[Optional[str]] = mapped_column(Text)
    products_services_en: Mapped[Optional[str]] = mapped_column(Text)

    website_address: Mapped[Optional[str]] = mapped_column(String(200))
    establishment_year: Mapped[Optional[int]] = mapped_column(Integer)     # سال تأسیس (شمسی، مثل 1373)

    province_fa: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    province_en: Mapped[Optional[str]] = mapped_column(String(100))
    city_fa: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    city_en: Mapped[Optional[str]] = mapped_column(String(100))

    size_fa: Mapped[Optional[str]] = mapped_column(String(100))            # اندازه شرکت (مثل «1001 تا 5000 نفر»)
    size_en: Mapped[Optional[str]] = mapped_column(String(100))
    ownership_fa: Mapped[Optional[str]] = mapped_column(String(100))       # نوع مالکیت (خصوصی / دولتی / ...)
    ownership_en: Mapped[Optional[str]] = mapped_column(String(100))
    activity_type_fa: Mapped[Optional[str]] = mapped_column(String(200))   # نوع فعالیت شرکت
    activity_type_en: Mapped[Optional[str]] = mapped_column(String(200))
    industry_fa: Mapped[Optional[str]] = mapped_column(String(200))        # صنعت اصلی شرکت
    industry_en: Mapped[Optional[str]] = mapped_column(String(200))

    industries_json: Mapped[Optional[list]] = mapped_column(JSON)          # همه صنایع شرکت
    benefits_json: Mapped[Optional[list]] = mapped_column(JSON)            # مزایای اعلام‌شده شرکت
    logo_url: Mapped[Optional[str]] = mapped_column(String(500))
    header_image_url: Mapped[Optional[str]] = mapped_column(String(500))
    is_governmental: Mapped[Optional[bool]] = mapped_column(Boolean)

    active_job_post_count: Mapped[Optional[int]] = mapped_column(Integer)  # تعداد اگهی فعال فعلی
    job_post_count: Mapped[Optional[int]] = mapped_column(Integer)         # کل اگهی‌های تاریخی شرکت
    interview_feedback_count: Mapped[Optional[int]] = mapped_column(Integer)

    score_total: Mapped[Optional[float]] = mapped_column(Float)            # امتیاز کل شرکت (از ۵)
    scores_json: Mapped[Optional[dict]] = mapped_column(JSON)              # امتیازهای تفکیکی (۱۳ فیلد)
    raw_json: Mapped[Optional[dict]] = mapped_column(JSON)                 # پاسخ خام کامل — هیچ داده‌ای از دست نمی‌رود

    scraped_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True)  # آخرین اسکرپ اختصاصی
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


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

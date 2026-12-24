"""مهاجرت افزونه‌ای «گام بعدی» — idempotent (اجرای مکرر کاملاً امن است).

چه می‌سازد:
  1) جدول جدید «companies» — پروفایل کامل شرکت‌ها
  2) ۲۵ ستون ساخت‌یافتهٔ جدید روی job_posts (فقط ALTER TABLE ADD COLUMN برای ستون‌های غایب)
  3) نمای «student_dataset_v1» با دقیقاً همان ۴۳ نام ستونی دیتاست قدیمی
     (منبع: HF JobVision/JobVision_Jobposts_Dataset — شامل تایپوی تاریخی
      «Comany_CompanyOwnershipTypesFa» که عمداً حفظ شده است)

قوانین ایمنی:
  - هیچ داده‌ای تغییر یا حذف نمی‌شود؛ فقط افزودن ساختار.
  - اجرای مکرر: ستون موجود را دوباره اضافه نمی‌کند؛ نمای موجود را بازساخت می‌کند.
  - SQLite ALTER TABLE ADD COLUMN آنی و غیرمخرب است؛ با زمان‌بند تداخل ندارد.

اجرا:  python -m scripts.migrate_v2
"""
import logging

from sqlalchemy import text

from app.database import Base, engine
from app import models  # noqa: F401  (ثبت مدل‌ها روی Base — برای create_all جدول companies)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
log = logging.getLogger("migrate_v2")

# ۲۵ ستون جدید job_posts: نام → نوع DDL
NEW_COLUMNS = {
    "gender_fa": "VARCHAR(60)",
    "industry_fa": "VARCHAR(100)",
    "industry_en": "VARCHAR(100)",
    "main_category_fa": "VARCHAR(200)",
    "secondary_categories_fa": "TEXT",
    "work_type_en": "VARCHAR(100)",
    "province_en": "VARCHAR(100)",
    "city_en": "VARCHAR(100)",
    "salary_can_be_shown": "BOOLEAN",
    "required_experience_years": "INTEGER",
    "related_experience_industry": "BOOLEAN",
    "work_days": "VARCHAR(200)",
    "language_skills": "TEXT",
    "software_skills": "TEXT",
    "academic_fields": "TEXT",
    "benefits_fa": "TEXT",
    "benefits_en": "TEXT",
    "disability_support": "BOOLEAN",
    "min_age": "INTEGER",
    "max_age": "INTEGER",
    "military_service": "BOOLEAN",
    "is_remote": "BOOLEAN",
    "is_internship": "BOOLEAN",
    "priority_local": "BOOLEAN",
    "company_id": "INTEGER",
}

# نمای خروجی دانشجویی — دقیقاً ۴۳ ستون با نام‌های قدیمی دیتاست HF
STUDENT_VIEW_SQL = """
CREATE VIEW student_dataset_v1 AS
SELECT
  ROW_NUMBER() OVER (ORDER BY (j.posted_at IS NULL) ASC, j.posted_at DESC, j.id DESC) AS "RowNumber",
  j.title                    AS "Jobpost_RawTitle",
  j.gender_fa                AS "Jobpost_PreferredGender",
  j.province                 AS "Jobpost_ProvinceFa",
  j.province_en              AS "Jobpost_ProvinceEn",
  j.job_type                 AS "Jobpost_WorkTypeFa",
  j.work_type_en             AS "Jobpost_WorkTypeEn",
  COALESCE(j.salary_can_be_shown, 0)      AS "Jobpost_SalaryCanBeShown",
  j.salary_min               AS "Jobpost_MinSalary",
  j.salary_max               AS "Jobpost_MaxSalary",
  j.main_category_fa         AS "Jobpost_MainJobCategory",
  j.secondary_categories_fa  AS "Jobpost_SecondaryJobCategories",
  j.industry_fa              AS "Jobpost_IndustryFa",
  j.industry_en              AS "Jobpost_IndustryEn",
  j.required_experience_years        AS "Jobpost_RequiredExperienceYears",
  COALESCE(j.related_experience_industry, 0) AS "Jobpost_RequiredRelatedExperienceInThisIndustry",
  j.work_days                AS "Jobpost_CompanyWorkTimesDescription",
  j.language_skills          AS "Jobpost_LanguageSkills",
  j.software_skills          AS "Jobpost_SoftwareSkills",
  j.academic_fields          AS "Jobpost_AcademicFields",
  j.benefits_fa              AS "Jobpost_BenefitFa",
  j.benefits_en              AS "Jobpost_BenefitEn",
  COALESCE(j.disability_support, 0)       AS "Jobpost_HasDisabilitySupport",
  j.min_age                  AS "Jobpost_RequiredMinAge",
  j.max_age                  AS "Jobpost_RequiredMaxAge",
  COALESCE(j.military_service, 0)         AS "Jobpost_RequiredMilitaryServiceCard",
  COALESCE(j.is_remote, 0)                AS "Jobpost_IsRemote",
  COALESCE(j.is_internship, 0)            AS "Jobpost_IsInternship",
  COALESCE(j.priority_local, 0)           AS "Jobpost_PriorityWithLocalCandidate",
  strftime('%Y-%m', j.posted_at) AS "Jobpost_ActivationTime_YEAR_MONTH",
  CASE WHEN c.establishment_year IS NOT NULL
       THEN CAST((CAST(strftime('%Y', 'now') AS INTEGER) - 621) - c.establishment_year AS TEXT)
       ELSE NULL END AS "Company_AgeFromEstablishmentYear",
  c.province_fa              AS "Company_ProvinceFa",
  c.province_en              AS "Company_ProvinceEn",
  c.city_fa                  AS "Company_CityFa",
  c.city_en                  AS "Company_CityEn",
  c.ownership_fa             AS "Comany_CompanyOwnershipTypesFa",
  c.ownership_en             AS "Company_CompanyOwnershipTypesEn",
  c.size_fa                  AS "Company_SizeFa",
  c.size_en                  AS "Company_SizeEn",
  c.activity_type_fa         AS "Company_ActivityTypeFa",
  c.activity_type_en         AS "Company_ActivityTypeEn",
  c.industry_fa              AS "Company_IndustryFa",
  c.industry_en              AS "Company_IndustryEn"
FROM job_posts j
LEFT JOIN companies c ON c.company_id = j.company_id
WHERE j.site = 'jobvision'
"""


def main():
    # ---------- ۱) ۲۵ ستون جدید job_posts ----------
    with engine.connect() as conn:
        cols = [r[1] for r in conn.execute(text("PRAGMA table_info(job_posts)"))]
        added = []
        for name, ddl in NEW_COLUMNS.items():
            if name not in cols:
                conn.execute(text(f"ALTER TABLE job_posts ADD COLUMN {name} {ddl}"))
                added.append(name)
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_job_posts_company_id ON job_posts (company_id)"))
        conn.commit()
    log.info("job_posts: %d ستون جدید اضافه شد %s", len(added), added)

    # ---------- ۲) جدول companies (فقط اگر وجود نداشته باشد) ----------
    Base.metadata.create_all(engine)
    with engine.connect() as conn:
        tables = [r[0] for r in conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))]
        log.info("companies ساخته شد: %s", ("companies" in tables))
        # ایندکس یکتا هم توسط مدل هم اینجا تضمین می‌شود
        conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS uq_companies_company_id ON companies (company_id)"))
        conn.commit()

    # ---------- ۳) نمای student_dataset_v1 (بازساخت هر بار برای همگام بودن) ----------
    with engine.connect() as conn:
        conn.execute(text("DROP VIEW IF EXISTS student_dataset_v1"))
        conn.execute(text(STUDENT_VIEW_SQL))
        conn.commit()
        # راستی‌آزمایی: تعداد ستون‌های نمای جدید باید دقیقاً ۴۳ باشد
        n = conn.execute(text("SELECT COUNT(*) FROM pragma_table_info('student_dataset_v1')")).scalar()
        log.info("نمای student_dataset_v1 ساخته شد — تعداد ستون‌ها: %d (انتظار: ۴۳)", n)

    log.info("مهاجرت گام بعدی کامل شد (فقط افزودنی — هیچ داده‌ای تغییر نکرد).")


if __name__ == "__main__":
    main()

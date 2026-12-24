"""سرویس مشترک شرکت‌ها — ثبت/به‌روزرسانی پروفایل شرکت در جدول companies.

دو منبع داده:
  1) شیء «company» جاسازی‌شده در پاسخ JobPost/Detail هر اگهی — بدون هیچ درخواست
     شبکه‌ای اضافه؛ از این به بعد همراه هر اگهی جدید خودکار ثبت می‌شود.
  2) پاسخ اختصاصی Company/Details?companyId=... — کامل‌ترین منبع (استان/شهر شرکت،
     آمار اگهی‌ها و امتیازها)؛ توسط scripts/scrape_companies.py استفاده می‌شود.

قوانین:
  - نسخهٔ جاسازی‌شده فقط فیلدهای خالی را پر می‌کند (هرگز دادهٔ موجود را خراب نمی‌کند).
  - نسخهٔ API «مرجع» است و مقادیر را تازه می‌کند (scraped_at ست می‌شود).
  - commit را caller انجام می‌دهد تا در تراکنش‌های گروهی بمانیم.
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import Company


def _fa(x):
    """عنوان فارسی از دیکشنری یا رشته."""
    if isinstance(x, dict):
        v = x.get("titleFa") or x.get("title") or x.get("nameFa") or x.get("name")
        return v.strip() if isinstance(v, str) and v.strip() else None
    if isinstance(x, str) and x.strip():
        return x.strip()
    return None


def _en(x):
    """عنوان انگلیسی از دیکشنری یا رشته."""
    if isinstance(x, dict):
        v = x.get("titleEn") or x.get("nameEn")
        return v.strip() if isinstance(v, str) and v.strip() else None
    if isinstance(x, str) and x.strip():
        return x.strip()
    return None


def _int(x):
    """تبدیل امن به int."""
    if isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return int(x)
    if isinstance(x, str) and x.strip().isdigit():
        return int(x)
    return None


def _fill(row: Company, mapping: dict, overwrite: bool = False):
    """مقادیر را فقط وقتی خالی‌اند (یا overwrite=True) ست می‌کند."""
    for attr, val in mapping.items():
        if val in (None, ""):
            continue
        cur = getattr(row, attr, None)
        if overwrite or cur in (None, ""):
            setattr(row, attr, val)


def upsert_company_from_embedded(db: Session, comp: dict) -> Company | None:
    """ثبت شرکت از شیء company داخل Detail API هر اگهی (بدون درخواست شبکه‌ای)."""
    if not isinstance(comp, dict):
        return None
    cid = _int(comp.get("id"))
    if cid is None:
        return None

    row = db.query(Company).filter(Company.company_id == cid).one_or_none()
    created = row is None
    if created:
        row = Company(company_id=cid)
        db.add(row)

    name = comp.get("name") if isinstance(comp.get("name"), dict) else {}
    brand = comp.get("brand") if isinstance(comp.get("brand"), dict) else {}
    desc = comp.get("description") if isinstance(comp.get("description"), dict) else {}
    short_d = comp.get("shortDescription") if isinstance(comp.get("shortDescription"), dict) else {}
    prods = comp.get("productsOrServices") if isinstance(comp.get("productsOrServices"), dict) else {}
    size = comp.get("size") if isinstance(comp.get("size"), dict) else {}
    ownership = comp.get("ownershipType") if isinstance(comp.get("ownershipType"), dict) else {}
    ctype = comp.get("companyType") if isinstance(comp.get("companyType"), dict) else {}
    score = comp.get("companyScore") if isinstance(comp.get("companyScore"), dict) else {}

    industries = comp.get("industries") if isinstance(comp.get("industries"), list) else []
    ind0 = industries[0] if industries and isinstance(industries[0], dict) else {}

    mapping = {
        "title_fa": _fa(name) or _fa(comp),
        "title_en": _en(name),
        "brand_fa": _fa(brand),
        "brand_en": _en(brand),
        "description_fa": desc.get("titleFa") if isinstance(desc.get("titleFa"), str) else None,
        "description_en": desc.get("titleEn") if isinstance(desc.get("titleEn"), str) else None,
        "short_description_fa": short_d.get("titleFa") if isinstance(short_d.get("titleFa"), str) else None,
        "short_description_en": short_d.get("titleEn") if isinstance(short_d.get("titleEn"), str) else None,
        "products_services_fa": prods.get("titleFa") if isinstance(prods.get("titleFa"), str) else None,
        "products_services_en": prods.get("titleEn") if isinstance(prods.get("titleEn"), str) else None,
        "website_address": comp.get("website") if isinstance(comp.get("website"), str) else None,
        "establishment_year": _int(comp.get("establishmentYear")),
        "size_fa": _fa(size),
        "size_en": _en(size),
        "ownership_fa": _fa(ownership),
        "ownership_en": _en(ownership),
        "activity_type_fa": _fa(ctype),
        "activity_type_en": _en(ctype),
        "industry_fa": _fa(ind0),
        "industry_en": _en(ind0),
        "industries_json": industries or None,
        "benefits_json": comp.get("benefits") if isinstance(comp.get("benefits"), list) and comp.get("benefits") else None,
        "logo_url": comp.get("logoUrl") if isinstance(comp.get("logoUrl"), str) else None,
        "header_image_url": comp.get("headerImageLink") if isinstance(comp.get("headerImageLink"), str) else None,
        "is_governmental": bool(comp.get("isGovernmentalCompany")) if comp.get("isGovernmentalCompany") is not None else None,
        "score_total": score.get("totalScore") if isinstance(score.get("totalScore"), (int, float)) else None,
        "scores_json": score or None,
    }
    _fill(row, mapping)
    row.updated_at = datetime.now(timezone.utc)
    if created:
        db.flush()
    return row


def upsert_company_from_api(db: Session, data: dict) -> Company | None:
    """ثبت/به‌روزرسانی شرکت از پاسخ کامل Company/Details — دادهٔ مرجع (scraped_at ست می‌شود)."""
    if not isinstance(data, dict) or not data:
        return None
    comp = data.get("company") if isinstance(data.get("company"), dict) else {}
    cid = _int(comp.get("id"))
    if cid is None:
        return None

    row = db.query(Company).filter(Company.company_id == cid).one_or_none()
    if row is None:
        row = Company(company_id=cid)
        db.add(row)

    score = data.get("companyScore") if isinstance(data.get("companyScore"), dict) else {}
    industries = data.get("industries") if isinstance(data.get("industries"), list) else []
    ind0 = industries[0] if industries and isinstance(industries[0], dict) else {}
    benefits = data.get("benefits") if isinstance(data.get("benefits"), list) else []

    mapping = {
        "title_fa": comp.get("titleFa") or comp.get("title"),
        "title_en": comp.get("titleEn"),
        "brand_fa": data.get("brandsFa"),
        "brand_en": data.get("brandsEn"),
        "description_fa": data.get("descriptionFa"),
        "description_en": data.get("descriptionEn"),
        "short_description_fa": data.get("shortDescriptionFa"),
        "short_description_en": data.get("shortDescriptionEn"),
        "products_services_fa": data.get("productsOrServicesFa"),
        "products_services_en": data.get("productsOrServicesEn"),
        "website_address": data.get("websiteAddress"),
        "establishment_year": _int(data.get("establishmentYear")),
        "province_fa": data.get("provinceFa"),
        "province_en": data.get("provinceEn"),
        "city_fa": data.get("cityFa"),
        "city_en": data.get("cityEn"),
        "size_fa": _fa(data.get("companySize")),
        "size_en": _en(data.get("companySize")),
        "ownership_fa": _fa(data.get("companyOwnership")),
        "ownership_en": _en(data.get("companyOwnership")),
        "activity_type_fa": _fa(data.get("companyType")),
        "activity_type_en": _en(data.get("companyType")),
        "industry_fa": _fa(ind0),
        "industry_en": _en(ind0),
        "industries_json": industries or None,
        "benefits_json": benefits or None,
        "logo_url": data.get("logoLink"),
        "header_image_url": data.get("headerImageLink"),
        "is_governmental": bool(data.get("isGovernmentalCompany")) if data.get("isGovernmentalCompany") is not None else None,
        "active_job_post_count": _int(data.get("activeJobPostCount")),
        "job_post_count": _int(data.get("jobPostCount")),
        "interview_feedback_count": _int(data.get("interviewFeedbackCount")),
        "score_total": score.get("totalScore") if isinstance(score.get("totalScore"), (int, float)) else None,
        "scores_json": score or None,
        "raw_json": data,
    }
    _fill(row, mapping, overwrite=True)
    now = datetime.now(timezone.utc)
    row.scraped_at = now
    row.updated_at = now
    db.flush()
    return row

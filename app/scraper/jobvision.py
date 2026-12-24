"""اسکرپر جاب‌ویژن (jobvision.ir) — با API داخلی سایت

منابع داده (ساختار تأییدشده ۲۰۲۶-۱۲):
  1) List API   : POST https://candidateapi.jobvision.ir/api/v1/JobPost/List
                   body: {"pageSize":30,"requestedPage":1,"sortBy":0,
                          "keyword":"","searchId":null}
                   -> data.jobPosts + data.totalCount
                   (در پاسخ رد‌شده isSuccess=false می‌آید — معمولا محدودیت موقت)
  2) Detail API : GET https://candidateapi.jobvision.ir/api/v1/JobPost/Detail?jobPostId={id}
                   -> data.location {province{titleFa}, city{titleFa}} | data.workType.titleFa
                   -> data.seniorityLevel.titleFa | data.salary {min,max,titleFa} | data.industry
                   -> data.activationTime.date | data.expireTime.date | data.skills | data.description
  3) Company API: GET https://candidateapi.jobvision.ir/api/v1/Company/Details?companyId={id}
                   -> استان/شهر شرکت، اندازه، مالکیت، نوع فعالیت، صنعت، وب‌سایت،
                      توضیحات Fa/En، محصولات، آمار اگهی‌ها و ۱۳ امتیاز شرکت
  4) Sitemap    : GET https://jobvision.ir/sitemap.xml (index) → فایل‌های jobposts-*.xml.gz

مقاوم‌سازی: نام کلیدهای response ممکن است به‌مرور تغییر کند؛ همه فیلدها با جستجوی
چندنامی و بازگشتی استخراج می‌شوند و JSON خام همیشه در ستون raw_json ذخیره می‌شود
تا هیچ داده‌ای از دست نرود و بعداً بتوان فیلدهای جدید را اضافه کرد.

گام بعدی (۲۰۲۶-۱۲-۲۴): تابع extract_extended_fields فیلدهای ساخت‌یافتهٔ دیتاست
قدیمی را از پاسخ Detail برمی‌دارد؛ هم در اسکرپ زنده و هم در بک‌فیل raw_json موجود
(scripts/extract_fields.py) از همین تابع استفاده می‌شود تا منطق یکتا بماند.
"""
import gzip as _gzip
import logging
import re
import xml.etree.ElementTree as ET

from app.scraper.base import (
    BaseScraper,
    find_by_keys,
    find_number,
    g,
    html_to_text,
    parse_date,
    parse_salary,
    to_float,
    to_str,
)

log = logging.getLogger(__name__)

BASE_URL = "https://jobvision.ir"
LIST_URL = "https://candidateapi.jobvision.ir/api/v1/JobPost/List"
DETAIL_URL = "https://candidateapi.jobvision.ir/api/v1/JobPost/Detail"
COMPANY_DETAILS_URL = "https://candidateapi.jobvision.ir/api/v1/Company/Details"
COMPANY_JOBPOSTS_URL = "https://candidateapi.jobvision.ir/api/v1/JobPost/GetListOfCompanyJobPosts"
SITEMAP_INDEX_URL = "https://jobvision.ir/sitemap.xml"      # index → jobposts-*.xml.gz
SITEMAP_URL = "https://jobvision.ir/sitemap/jobposts.xml"   # آدرس قدیمی — فقط fallback
PAGE_SIZE = 30
SORT_NEWEST = 0


def _first_title(value):
    """از لیست/دیکشنری احتمالی مقادیر مرتبط، عنوان فارسی/انگلیسی را برمی‌گرداند."""
    if isinstance(value, dict):
        return value.get("titleFa") or value.get("title") or value.get("titleEn") or value.get("name")
    if isinstance(value, list) and value:
        first = value[0]
        if isinstance(first, dict):
            return first.get("titleFa") or first.get("title") or first.get("titleEn") or first.get("name")
        return str(first)
    return value if isinstance(value, str) else None


def _nested_date(d, key):
    """از زیرشیء تاریخ‌دار مثل activationTime/expireTime مقدار date را برمی‌دارد."""
    v = (d or {}).get(key)
    if isinstance(v, dict):
        return parse_date(v.get("date"))
    return parse_date(v)


def _dict_at(d, key):
    """دیکشنری امن؛ اگر کلید دیکشنری نبود dict خالی."""
    v = (d or {}).get(key)
    return v if isinstance(v, dict) else {}


def _list_at(d, key):
    """لیست امن؛ اگر کلید لیست نبود list خالی."""
    v = (d or {}).get(key)
    return v if isinstance(v, list) else []


def extract_skills(data):
    """مهارت‌ها را از هر شاخه‌ای از response پیدا و یکتاسازی می‌کند."""
    raw = find_by_keys(data, ("skill",))
    out, seen = [], set()

    def collect(x):
        if isinstance(x, dict):
            t = x.get("title") or x.get("titleFa") or x.get("name")
            if isinstance(t, str):
                out.append(t.strip())
            else:
                for v in x.values():
                    collect(v)
        elif isinstance(x, list):
            for i in x:
                collect(i)
        elif isinstance(x, str) and len(x) < 60:
            out.append(x.strip())

    if raw is not None:
        collect(raw)
    uniq = []
    for s in out:
        if s and s.lower() not in seen:
            seen.add(s.lower())
            uniq.append(s)
    return uniq[:30] or None


def extract_extended_fields(data: dict) -> dict:
    """فیلدهای ساخت‌یافتهٔ گام بعدی را از پاسخ Detail استخراج می‌کند.

    خروجی: gender_fa, industry_fa/en, main_category_fa, secondary_categories_fa,
    work_type_en, province_en, city_en, salary_can_be_shown,
    required_experience_years, related_experience_industry, work_days,
    language_skills, software_skills, academic_fields, benefits_fa/en,
    disability_support, min_age, max_age, military_service, is_remote,
    is_internship, priority_local, company_id, company_detail

    کلید «company_detail» ستون دیتابیس نیست — برای ثبت شرکت در جدول companies است
    و لایه‌های ذخیره‌سازی باید آن را کنار بگذارند (pipeline/fill_details).
    """
    out: dict = {}

    # جنسیت مطلوب
    gender = to_str(_first_title(data.get("gender")))
    if gender:
        out["gender_fa"] = gender

    # صنعت اگهی (فا/ان)
    ind = _dict_at(data, "industry")
    if ind.get("titleFa"):
        out["industry_fa"] = to_str(ind.get("titleFa"))
    if ind.get("titleEn"):
        out["industry_en"] = to_str(ind.get("titleEn"))

    # دسته‌های شغلی: اولی = اصلی، بقیه = فرعی
    cats = [c for c in _list_at(data, "jobCategories") if isinstance(c, dict)]
    main_cat = to_str(_first_title(cats))
    if main_cat:
        out["main_category_fa"] = main_cat
    if len(cats) > 1:
        secs = []
        for c in cats[1:]:
            t = to_str(_first_title(c))
            if t:
                secs.append(t)
        if secs:
            out["secondary_categories_fa"] = " | ".join(secs)

    # نوع همکاری (انگلیسی) — فارسی‌اش در job_type موجود است
    wt = _dict_at(data, "workType")
    if wt.get("titleEn"):
        out["work_type_en"] = to_str(wt.get("titleEn"))

    # استان/شهر (انگلیسی) — فارسی‌اش جداگانه در همان fetch_detail پر می‌شود
    loc = data.get("location") or data.get("locations") or data.get("jobLocations")
    if isinstance(loc, dict):
        prov_obj = _dict_at(loc, "province")
        city_obj = _dict_at(loc, "city")
        if prov_obj.get("titleEn"):
            out["province_en"] = to_str(prov_obj.get("titleEn"))
        if city_obj.get("titleEn"):
            out["city_en"] = to_str(city_obj.get("titleEn"))
    elif isinstance(loc, list) and loc and isinstance(loc[0], dict):
        prov_obj = _dict_at(loc[0], "province")
        city_obj = _dict_at(loc[0], "city")
        if prov_obj.get("titleEn"):
            out["province_en"] = to_str(prov_obj.get("titleEn"))
        if city_obj.get("titleEn"):
            out["city_en"] = to_str(city_obj.get("titleEn"))

    # حقوق اعلام شده؟ — برای همهٔ اگهی‌های دارای جزئیات True/False (مطابق دیتاست قدیمی)
    sal = data.get("salary")
    sal_d = sal if isinstance(sal, dict) else {}
    out["salary_can_be_shown"] = bool(
        sal_d.get("titleFa") or sal_d.get("title") or sal_d.get("titleEn")
        or sal_d.get("min") is not None or sal_d.get("max") is not None
    )

    # سابقهٔ کار لازم (سال) + بولی مرتبط‌بودن
    req_years = data.get("requiredRelatedExperienceYears")
    if isinstance(req_years, (int, float)) and not isinstance(req_years, bool):
        out["required_experience_years"] = int(req_years)
        out["related_experience_industry"] = req_years > 0

    # روزهای کاری
    wd = to_str(data.get("workDays"))
    if wd:
        out["work_days"] = wd

    # زبان‌های موردنیاز با سطح
    lang_parts = []
    for item in _list_at(data, "languageRequirements"):
        if isinstance(item, dict):
            lang = to_str(_first_title(item.get("language")))
            lvl = to_str(_first_title(item.get("level")))
            lang_parts.append(f"{lang} ({lvl})" if lang and lvl else (lang or ""))
        elif isinstance(item, str):
            lang_parts.append(item.strip())
    lang_parts = [p for p in lang_parts if p]
    if lang_parts:
        out["language_skills"] = " | ".join(lang_parts)

    # نرم‌افزارهای موردنیاز با سطح
    sw_parts = []
    for item in _list_at(data, "softwareRequirements"):
        if isinstance(item, dict):
            s = _dict_at(item, "software")
            name = to_str(s.get("titleFa") or s.get("titleEn") or s.get("title"))
            lvl = to_str(_first_title(item.get("skill")))
            sw_parts.append(f"{name} ({lvl})" if name and lvl else (name or ""))
        elif isinstance(item, str):
            sw_parts.append(item.strip())
    sw_parts = [p for p in sw_parts if p]
    if sw_parts:
        out["software_skills"] = " | ".join(sw_parts)

    # رشته‌های تحصیلی با مقطع
    ac_parts = []
    for item in _list_at(data, "academicRequirements"):
        if isinstance(item, dict):
            f = _dict_at(item, "academicField")
            d = _dict_at(item, "degreeLevel")
            field = to_str(f.get("titleFa") or f.get("titleEn") or f.get("title"))
            deg = to_str(d.get("titleFa") or d.get("titleEn") or d.get("title"))
            ac_parts.append(f"{field} ({deg})" if field and deg else (field or ""))
        elif isinstance(item, str):
            ac_parts.append(item.strip())
    ac_parts = [p for p in ac_parts if p]
    if ac_parts:
        out["academic_fields"] = " | ".join(ac_parts)

    # مزایای اگهی (فا/ان)
    bf, be = [], []
    for item in _list_at(data, "benefits"):
        if isinstance(item, dict):
            fa = to_str(item.get("titleFa") or item.get("title"))
            en = to_str(item.get("titleEn"))
            if fa:
                bf.append(fa)
            if en:
                be.append(en)
    if bf:
        out["benefits_fa"] = " | ".join(bf)
    if be:
        out["benefits_en"] = " | ".join(be)

    # بولی‌های سادهٔ اگهی
    if data.get("suitableForDisabled") is not None:
        out["disability_support"] = bool(data.get("suitableForDisabled"))
    if data.get("shouldDoneMilitaryService") is not None:
        out["military_service"] = bool(data.get("shouldDoneMilitaryService"))
    if data.get("isRemote") is not None:
        out["is_remote"] = bool(data.get("isRemote"))
    if data.get("isInternship") is not None:
        out["is_internship"] = bool(data.get("isInternship"))
    if data.get("priorityWithLocalCandidate") is not None:
        out["priority_local"] = bool(data.get("priorityWithLocalCandidate"))
    elif "priorityWithLocalCandidate" in data:
        # کلید هست ولی null — یعنی اولویت بومی ندارد (مطابق رفتار سایت)
        out["priority_local"] = False

    # سن مجاز
    amin = data.get("requiredAgeMin")
    if isinstance(amin, (int, float)) and not isinstance(amin, bool):
        out["min_age"] = int(amin)
    amax = data.get("requiredAgeMax")
    if isinstance(amax, (int, float)) and not isinstance(amax, bool):
        out["max_age"] = int(amax)

    # پیوند شرکت + کل پروفایل جاسازی‌شده برای جدول companies
    company = data.get("company") if isinstance(data.get("company"), dict) else {}
    cid = company.get("id")
    if cid is not None:
        try:
            out["company_id"] = int(cid)
        except (TypeError, ValueError):
            pass
        if company:
            out["company_detail"] = company

    return out


class JobVisionScraper(BaseScraper):
    site_name = "jobvision"
    base_url = BASE_URL

    # ---------------- لیست اگهی‌ها (تشخیص اگهی جدید) ----------------

    def fetch_listings(self, page: int = 1):
        """یک صفحه از جدیدترین اگهی‌ها: -> (items, has_more)"""
        payload = {
            "pageSize": PAGE_SIZE,
            "requestedPage": page,
            "sortBy": SORT_NEWEST,      # 0 = جدیدترین
            "keyword": self.keyword,
            "searchId": None,
        }
        # توجه: کلید searchTimeRange حذف شده است — سرور جاب‌ویژن آن را با
        # {"isSuccess":false,"statusCode":1} و HTTP 500 رد می‌کند (تست‌شده ۲۰۲۶-۱۲-۱۱)
        # و همین باعث fallback دائمی به سایت‌مپ شده بود (سایت‌مپ اگهی‌های تازه را ندارد).
        resp = self.post_json(LIST_URL, payload)
        if isinstance(resp, dict) and resp.get("isSuccess") is False:
            # معمولا محدودیت موقت (rate-limit) — توقف آرام این اجرا؛ اجرای بعدی زمان‌بند دوباره تلاش می‌کند
            log.warning("jobvision | List API رد شد (statusCode=%s) — احتمال محدودیت موقت؛ اجرای بعدی تلاش می‌کند", resp.get("statusCode"))
            return [], False
        data = (resp or {}).get("data") or {}
        rows = data.get("jobPosts") or []
        # شمارش کل: API جدید jobPostCount می‌دهد (نام قدیمی: totalCount)
        total = int(data.get("jobPostCount") or data.get("totalCount") or 0)
        items = [self._normalize_list_item(r) for r in rows]
        items = [i for i in items if i.get("source_id") and i.get("title")]
        has_more = (page * PAGE_SIZE) < total and len(rows) > 0
        log.info("jobvision | صفحه %d: %d اگهی (totalCount=%d)", page, len(items), total)
        return items, has_more

    def _normalize_list_item(self, row: dict) -> dict:
        jid = str(g(row, "id", "jobPostId", "jobPostID") or "")
        company = row.get("company") if isinstance(row.get("company"), dict) else {}
        logo = company.get("logo") or g(row, "companyLogo", "logo")

        city = province = None
        loc = row.get("locations") or row.get("location") or row.get("jobLocations")
        if isinstance(loc, dict):
            city = to_str(loc.get("city"))
            province = to_str(loc.get("province")) or city
        elif isinstance(loc, list) and loc:
            first = loc[0]
            if isinstance(first, dict):
                city = to_str(first.get("city") or first.get("title") or first.get("name"))
                province = to_str(first.get("province")) or city
            else:
                city = province = to_str(first)
        elif isinstance(loc, str):
            city = province = to_str(loc) or None

        job_type = to_str(_first_title(
            row.get("workType") or row.get("workTypes") or row.get("jobTypes") or row.get("jobType")
        ))
        work_mode = to_str(_first_title(
            row.get("workMode") or row.get("workModes") or row.get("cooperationTypes")
        ))
        if not work_mode and row.get("isRemote"):
            work_mode = "دورکار"
        exp = to_str(_first_title(
            row.get("seniorityLevel") or row.get("experienceLevels") or row.get("experience")
        ))
        category = to_str(_first_title(
            row.get("jobCategories") or row.get("jobCategory") or row.get("industry")
        ))

        sal = row.get("salary") if isinstance(row.get("salary"), dict) else {}
        salary_text = to_str(row.get("salaryText") or sal.get("titleFa") or sal.get("title") or sal.get("titleEn"))
        smin = to_float(sal.get("min")) if sal else None
        smax = to_float(sal.get("max")) if sal else None
        if smin is None or smax is None:
            tmin, tmax = parse_salary(salary_text)
            smin = smin if smin is not None else tmin
            smax = smax if smax is not None else tmax

        posted = (
            parse_date(g(row, "publishDateTime", "lastUpdateDateTime", "createDateTime", "datePosted"))
            or _nested_date(row, "activationTime")
            or _nested_date(row, "firstActivationTime")
        )

        title = to_str(row.get("title") or row.get("jobPostTitle")) or ""
        company_name = (
            to_str(company.get("name"))
            or to_str(company.get("namePersian"))
            or to_str(company.get("titleFa"))
            or to_str(company.get("titleEn"))
            or to_str(g(row, "companyName"))
        )

        return {
            "source_id": jid,
            "title": title,
            "company_name": company_name,
            "company_logo_url": str(logo) if logo else None,
            "province": province,
            "city": city,
            "job_type": job_type,
            "work_mode": work_mode,
            "experience_level": exp,
            "category": category,
            "salary_min": smin,
            "salary_max": smax,
            "salary_text": salary_text,
            "posted_at": posted,
            "skills": extract_skills(row),
            "url": f"{BASE_URL}/jobs/{jid}",
            "raw": row,
        }

    # ---------------- جزئیات کامل هر اگهی ----------------

    def fetch_detail(self, source_id: str, url=None) -> dict:
        resp = self.get_json(DETAIL_URL, params={"jobPostId": source_id})
        data = (resp or {}).get("data") or {}
        if not data:
            raise ValueError(f"پاسخ خالی از Detail API برای {source_id}")

        out = {"url": url or f"{BASE_URL}/jobs/{source_id}"}

        title = to_str(g(data, "title", "jobPostTitle"))
        if title:
            out["title"] = title

        company = data.get("company") if isinstance(data.get("company"), dict) else {}
        # در Detail API نام شرکت می‌تواند رشته یا شیء {titleFa, titleEn} باشد — to_str هر دو را پوشش می‌دهد
        company_name = (
            to_str(company.get("name"))
            or to_str(company.get("namePersian"))
            or to_str(company.get("titleFa"))
            or to_str(company.get("titleEn"))
            or to_str(company.get("title"))
            or to_str(g(data, "companyName"))
        )
        if company_name:
            out["company_name"] = company_name
        logo = company.get("logo") or g(data, "companyLogo", "logo")
        if logo:
            out["company_logo_url"] = str(logo)

        category = to_str(_first_title(data.get("jobCategories"))) or to_str(_first_title(data.get("industry")))
        if category:
            out["category"] = category
        job_type = to_str(_first_title(data.get("workType") or data.get("workTypes") or data.get("jobTypes") or data.get("jobType")))
        if job_type:
            out["job_type"] = job_type
        work_mode = to_str(_first_title(data.get("workMode") or data.get("workModes") or data.get("cooperationTypes")))
        if not work_mode and data.get("isRemote"):
            work_mode = "دورکار"
        if work_mode:
            out["work_mode"] = work_mode
        exp = to_str(_first_title(data.get("seniorityLevel") or data.get("experienceLevels") or data.get("experience")))
        if exp:
            out["experience_level"] = exp

        loc = data.get("location") or data.get("locations") or data.get("jobLocations")
        if isinstance(loc, dict):
            city = to_str(loc.get("city"))
            province = to_str(loc.get("province"))
            if city or province:
                out["city"] = city or province
                out["province"] = province or city
        elif isinstance(loc, list) and loc and isinstance(loc[0], dict):
            city = to_str(loc[0].get("city") or loc[0].get("title"))
            province = to_str(loc[0].get("province")) or city
            if city:
                out["city"] = city
                out["province"] = province

        sal = data.get("salary") if isinstance(data.get("salary"), dict) else {}
        smin = to_float(sal.get("min")) if sal else None
        smax = to_float(sal.get("max")) if sal else None
        salary_text = to_str(sal.get("titleFa") or sal.get("title") or sal.get("titleEn")) if sal else None
        if smin is None:
            smin = find_number(data, ("minSalary", "salaryFrom"))
        if smax is None:
            smax = find_number(data, ("maxSalary", "salaryTo"))
        if not salary_text:
            salary_text = to_str(data.get("salaryText") or data.get("salaryTitle"))
        if smin is not None and smax is not None and smin > smax:
            smin, smax = smax, smin
        if smin is not None:
            out["salary_min"] = smin
        if smax is not None:
            out["salary_max"] = smax
        if salary_text:
            out["salary_text"] = salary_text

        posted = (
            _nested_date(data, "activationTime")
            or _nested_date(data, "firstActivationTime")
            or parse_date(find_by_keys(data, ("publishDateTime", "createDateTime", "datePosted")))
        )
        if posted:
            out["posted_at"] = posted
        deadline = _nested_date(data, "expireTime") or parse_date(
            find_by_keys(data, ("applicationDeadline", "deadlineDateTime", "validThrough", "deadline"))
        )
        if deadline:
            out["deadline"] = deadline

        skills = extract_skills(data)
        if skills:
            out["skills"] = skills

        desc_html = find_by_keys(data, ("description",))
        if desc_html:
            text = html_to_text(desc_html)
            if text:
                out["description"] = text

        # ---------- گام بعدی: فیلدهای ساخت‌یافته برای بازسازی کامل دیتاست قدیمی ----------
        out.update(extract_extended_fields(data))

        out["raw"] = data
        return out

    # ---------------- جزئیات کامل شرکت (گام بعدی) ----------------

    def fetch_company(self, company_id):
        """پروفایل کامل یک شرکت — شامل استان/شهر شرکت، آمار و امتیازها.

        بازگشت None = شرکت نامعتبر/حذف‌شده (مثل id=0) — وضعیت قطعی.
        ValueError = پاسخ ردشده (احتمالاً محدودیت موقت) — وضعیت گذرا.
        """
        resp = self.get_json(COMPANY_DETAILS_URL, params={"companyId": int(company_id)})
        if isinstance(resp, dict) and resp.get("isSuccess") is False:
            raise ValueError(f"پاسخ ردشده برای شرکت {company_id}: statusCode={resp.get('statusCode')}")
        data = (resp or {}).get("data") or {}
        if not data:
            return None
        return data

    def fetch_company_jobposts(self, company_id):
        """لیست اگهی‌های یک شرکت با فیلدهای properties (سابقهٔ لازم، حقوق اعلامی، ...).

        نکتهٔ مهم: Detail API فیلد requiredRelatedExperienceYears را همیشه null می‌دهد؛
        مقدار واقعی (سال سابقهٔ لازم) فقط در properties همین لیست است.
        """
        resp = self.get_json(COMPANY_JOBPOSTS_URL, params={"companyId": int(company_id)})
        if isinstance(resp, dict) and resp.get("isSuccess") is False:
            raise ValueError(f"پاسخ ردشده برای اگهی‌های شرکت {company_id}: statusCode={resp.get('statusCode')}")
        data = (resp or {}).get("data") if isinstance(resp, dict) else resp
        if data is None:
            return []
        return data if isinstance(data, list) else []

    # ---------------- بک‌فیل کامل از سایت‌مپ ----------------

    def fetch_sitemap_ids(self):
        """همه شناسه‌های اگهی را از sitemap index (فایل‌های jobposts-*.xml.gz) می‌گیرد."""
        resp = self.get(SITEMAP_INDEX_URL)
        root = ET.fromstring(resp.content)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        files = [
            (loc.text or "").strip()
            for loc in root.findall(".//sm:loc", ns)
            if "jobposts" in (loc.text or "")
        ]
        if not files:
            log.warning("jobvision | فایل jobposts در sitemap index پیدا نشد؛ fallback به آدرس قدیمی")
            files = [SITEMAP_URL]
        log.info("jobvision | sitemap index: %d فایل اگهی‌ها", len(files))

        ids, seen = [], set()
        for url in files:
            try:
                r = self.get(url)
                content = r.content
                if url.endswith(".gz") or content[:2] == b"\x1f\x8b":
                    content = _gzip.decompress(content)
                part = ET.fromstring(content)
                added = 0
                for loc in part.findall(".//sm:loc", ns):
                    m = re.search(r"/jobs/(?:job-detail/)?(\d+)", loc.text or "")
                    if m and m.group(1) not in seen:
                        seen.add(m.group(1))
                        ids.append(m.group(1))
                        added += 1
                log.info("jobvision | %s: +%d شناسه (مجموع %d)", url.rsplit("/", 1)[-1], added, len(ids))
            except Exception as exc:
                log.warning("jobvision | خواندن %s ناکام ماند: %s", url, exc)
        if not ids:
            log.warning("jobvision | هیچ شناسه‌ای از sitemap گرفته نشد")
        else:
            log.info("jobvision | کل شناسه‌های اگهی از sitemap: %d", len(ids))
        return ids

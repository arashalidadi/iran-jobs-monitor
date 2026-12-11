"""اسکرپر جاب‌ویژن (jobvision.ir) — با API داخلی سایت

منابع داده (ساختار تأییدشده ۲۰۲۶-۱۲):
  1) List API   : POST https://candidateapi.jobvision.ir/api/v1/JobPost/List
                   body: {"pageSize":30,"requestedPage":1,"sortBy":0,"searchTimeRange":0,
                          "keyword":"","searchId":null}
                   -> data.jobPosts + data.totalCount
                   (در پاسخ رد‌شده isSuccess=false می‌آید — معمولا محدودیت موقت)
  2) Detail API : GET https://candidateapi.jobvision.ir/api/v1/JobPost/Detail?jobPostId={id}
                   -> data.location {province{titleFa}, city{titleFa}} | data.workType.titleFa
                   -> data.seniorityLevel.titleFa | data.salary {min,max,titleFa} | data.industry
                   -> data.activationTime.date | data.expireTime.date | data.skills | data.description
  3) Sitemap    : GET https://jobvision.ir/sitemap.xml (index) → فایل‌های jobposts-*.xml.gz

مقاوم‌سازی: نام کلیدهای response ممکن است به‌مرور تغییر کند؛ همه فیلدها با جستجوی
چندنامی و بازگشتی استخراج می‌شوند و JSON خام همیشه در ستون raw_json ذخیره می‌شود
تا هیچ داده‌ای از دست نرود و بعداً بتوان فیلدهای جدید را اضافه کرد.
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

        out["raw"] = data
        return out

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

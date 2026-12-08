"""کلاس پایه اسکرپرها + ابزارهای مشترک استخراج داده."""
import logging
import re
import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)

BROWSER_HEADERS = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "fa-IR,fa;q=0.9,en;q=0.8",
    "content-type": "application/json",
    "user-agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
}

FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٫،", "0123456789..")


def g(d, *keys, default=None):
    """اولین مقدار غیرخالی از بین چند نام کلید احتمالی را برمی‌گرداند."""
    if not isinstance(d, dict):
        return default
    for k in keys:
        if k in d and d[k] not in (None, "", []):
            return d[k]
    return default


def find_by_keys(data, patterns):
    """جستجوی بازگشتی در دیکشنری تودرتو بر اساس بخشی از نام کلید (case-insensitive)."""
    if isinstance(data, dict):
        for k, v in data.items():
            kl = k.lower()
            if any(str(p).lower() in kl for p in patterns) and v not in (None, "", []):
                return v
            found = find_by_keys(v, patterns)
            if found is not None:
                return found
    elif isinstance(data, list):
        for item in data:
            found = find_by_keys(item, patterns)
            if found is not None:
                return found
    return None


def find_number(data, patterns):
    """یک عدد از فیلدهایی که نامشان با الگوها می‌خواند استخراج می‌کند."""
    val = find_by_keys(data, patterns)
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        m = re.search(r"[\d,]+", val)
        if m:
            return float(m.group().replace(",", ""))
    return None


def parse_salary(text):
    """از متن حقوق مثل «از ۲۰ تا ۳۵ میلیون تومان» دو عدد استخراج می‌کند."""
    if not text or not isinstance(text, str):
        return None, None
    t = str(text).translate(FA_DIGITS)
    nums = [float(n.replace(",", "")) for n in re.findall(r"\d+(?:[.,]\d+)?", t)]
    if not nums:
        return None, None
    if len(nums) == 1:
        return nums[0], nums[0]
    return min(nums), max(nums)


def parse_date(value):
    """تبدیل مقدار تاریخ (ISO و فرمت‌های رایج) به datetime با timezone UTC."""
    if value in (None, "", []):
        return None
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        return None
    value = value.strip().translate(FA_DIGITS)
    candidates = [value, value[:19], value[:10]]
    for v in candidates:
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d"):
            try:
                return datetime.strptime(v, fmt).replace(tzinfo=timezone.utc)
            except ValueError:
                continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def to_str(value):
    """تبدیل مقادیر پیچیده (dict/list) به رشتهٔ قابل ذخیره در ستون‌های متنی.

    APIها گاهی به‌جای رشته یک شیء می‌دهند؛ مثل company.name = {"titleFa": ..., "titleEn": ...}
    این تابع همهٔ حالت‌ها را به یک رشتهٔ تمیز تبدیل می‌کند تا ذخیره‌سازی هرگز نشکند.
    """
    if value in (None, "", []):
        return None
    if isinstance(value, str):
        v = value.strip()
        return v or None
    if isinstance(value, dict):
        v = (
            value.get("titleFa")
            or value.get("title")
            or value.get("titleEn")
            or value.get("name")
            or value.get("namePersian")
            or value.get("text")
        )
        return to_str(v)
    if isinstance(value, list):
        for item in value:
            s = to_str(item)
            if s:
                return s
        return None
    return str(value)


def to_float(value):
    """تبدیل امن به float؛ در غیر این صورت None."""
    if value in (None, "", []):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        t = value.strip().translate(FA_DIGITS)
        m = re.search(r"[\d,]+", t)
        if m:
            try:
                return float(m.group().replace(",", ""))
            except ValueError:
                return None
    return None


def html_to_text(html_str):
    """تبدیل HTML توضیحات به متن ساده."""
    if not html_str:
        return None
    soup = BeautifulSoup(str(html_str), "lxml")
    text = soup.get_text("\n", strip=True)
    return text or None


class BaseScraper(ABC):
    """کلاس پایه همه اسکرپرها — مدیریت session، تاخیر محترمانه و HTTP."""

    site_name = "base"
    base_url = ""

    def __init__(self, delay: float = 1.5, timeout: int = 20, max_pages: int = 0, keyword: str = ""):
        self.delay = delay
        self.timeout = timeout
        self.max_pages = max_pages or 0
        self.keyword = keyword or ""
        self.session = requests.Session()
        self.session.headers.update(BROWSER_HEADERS.copy())

    def _sleep(self):
        time.sleep(self.delay)

    def get(self, url, **kw):
        r = self.session.get(url, timeout=self.timeout, **kw)
        r.raise_for_status()
        return r

    def post(self, url, **kw):
        r = self.session.post(url, timeout=self.timeout, **kw)
        r.raise_for_status()
        return r

    def post_json(self, url, payload):
        return self.post(url, json=payload).json()

    def get_json(self, url, params=None):
        return self.get(url, params=params).json()

    @abstractmethod
    def fetch_listings(self, page: int = 1):
        """-> (list[dict], has_more) — اگهی‌های یک صفحه به‌صورت نرمال‌شده."""

    @abstractmethod
    def fetch_detail(self, source_id: str, url=None):
        """-> dict — جزئیات کامل یک اگهی."""

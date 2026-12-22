# تحلیل منبع: Daneshkar (دانشکار)

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

**دامنه canonical:** `https://daneshkar.net` | **آخرین مشاهده:** ۲۰۲۶-۱۲-۲۱ UTC
**نتیجه:** **Conditional (نامعلوم)** — sitemap و robots موجودند ولی ساختار آگهی/جزئیات در این فاز اثبات نشد؛ عنوان سایت بر آموزش تمرکز دارد.

## A. هویت
- صفحهٔ اصلی: HTTP 200، ۴۰۰٬۰۰۰ بایت (سقف خواندن ما)، `lang="fa"`، عنوان «اولین سایت کاریابی و استخدام ایران با تمرکز بر آموزش»، canonical `https://daneshkar.net`؛ JSON-LD `WebPage`, `WebSite`, `ContactPoint`, `PostalAddress` [OBSERVED].

## B. سیاست و دسترسی
### robots.txt (`https://daneshkar.net/robots.txt`, 2026-12-21، ۱۴۵ بایت)
- `Disallow: /dashboard/`, `/*?*search_term=`, `/*/keyword/`, `/cart/`؛ `Sitemap: https://daneshkar.net/sitemap.xml` [OBSERVED].

### سیاست داده
- `sitemap-common.xml` شامل صفحات عمومی (درباره ما، تماس، کارفرمایان، استخدام تضمینی، مشاغل، شرکت‌ها) بود؛ لینک «قوانین/شرایط استفاده» در آن دیده نشد [OBSERVED].
- بند داده/استخراج: `[UNKNOWN]`.

## C. سطوح عمومی
| سطح | آدرس | وضعیت | برچسب |
|---|---|---|---|
| Sitemap index | `https://daneshkar.net/sitemap.xml` | 200؛ شامل `bootcamp`, `test`, `common`, `jobs-sitemap.xml`, `blog`, `company-sitemap.xml`, `skillcamp` | [OBSERVED] |
| Sitemap شغل‌ها | `jobs-sitemap.xml` (۱۵٬۴۱۰ بایت) | همهٔ URLها `/jobs/category/<slug>` بودند (دستهٔ شغلی، نه آگهی) | [OBSERVED] |
| Listing | `/jobs` | 200؛ `rel="next" href="/jobs?page_no=2&tab=0"`؛ عنوان «جست‌وجوی آگهی استخدام»؛ **هیچ لینک آگهی جزئی در HTML سرور نبود** (فقط ۵ لینک دستهٔ `/jobs/category/...`) → محتوای کلاینتی | [OBSERVED] |
| Listing دسته | `/jobs/category/programming` | 200؛ عنوان «استخدام برنامه‌نویس … | دانشکار» | [OBSERVED] |
| Detail | الگوی `/jobs/<id>` یا مشابه | در این فاز اثبات نشد | [UNKNOWN] |
| شرکت | `/company/<...>` (در sitemap شرکت‌ها) | — | [OBSERVED sitemap] |
| JSON-LD شغلی | — | در صفحات واکشی‌شده `JobPosting` نبود | [OBSERVED] |

## D. رفتار
- صفحه‌بندی: `page_no=N&tab=0` [OBSERVED].
- شناسه/آرشیو/ترتیب/نرخ تغییر: [UNKNOWN].

## E. ماتریس پوشش داده
همهٔ فیلدها `[UNKNOWN]` — چون Detail قابل مشاهده در HTML سرور یافت نشد و sitemap شغل‌ها فقط دسته‌ها را دارد. باید در فاز بعد:
1. از API داخلی اپ Next.js (payload پرواز) یا درخواست‌های XHR یک نمونهٔ آگهی ثبت شود.
2. یا از مدیر خواسته شود یک URL نمونهٔ آگهی در اختیار بگذارد.

## F. سیاست جمع‌آوری پیشنهادی (در صورت ادامهٔ بررسی)
- کشف: ابتدا یافتن منبع دادهٔ واقعی (API/JSON داخلی)؛ sitemap فعلی برای کشف آگهی کافی نیست.
- نرخ ≤ ۱ درخواست/۲ ثانیه؛ پرهیز از مسیرهای بلاک‌شده در robots.

## G. تصمیم، ریسک، هزینه
- مزیت: برند شناخته‌شده در حوزهٔ فنی/آموزش [INFERRED].
- کاستی [OBSERVED]: HTML سرور فاقد آگهی؛ sitemap فقط دسته؛ سیاست داده نامعلوم.
- هزینهٔ مهندسی: بالا (نیاز به مهندسی معکوس API داخلی).
- تصمیم: **Conditional — نیازمند بررسی تکمیلی؛ در اولویت‌بندی فعلی پایین**.

## پرسش‌های باز
1. آیا دانشکار یک نمونهٔ URL آگهی شغلی (detail) دارد که تحلیل روی آن انجام شود؟
2. سیاست داده/شرایط استفادهٔ دانشکار چیست؟
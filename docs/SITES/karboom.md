# تحلیل منبع: Karboom (کاربوم)

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

**دامنه canonical:** `https://karboom.io` | **آخرین مشاهده:** ۲۰۲۶-۱۲-۲۱ UTC
**نتیجه:** **Conditional** — بهترین گزینهٔ فنی بعد از JobVision از نظر ساختار داده (JobPosting JSON-LD + sitemap تفکیک‌شده)، اما بند صریح منع استخراج برنامه‌ای در شرایط استفاده دیده شد که نیازمند تصمیم مدیر است.

## A. هویت
- صفحهٔ اصلی: HTTP 200، ۱۰۳٬۲۹۹ بایت، `lang="fa"`, canonical `https://karboom.io` [OBSERVED].
- مالک طبق شرایط استفاده: «شرکت توسعه سرمایه انسانی آریا سابین» [DOC: `https://karboom.io/terms-and-conditions`, 2026-12-21].

## B. سیاست و دسترسی
### robots.txt (`https://karboom.io/robots.txt`, 2026-12-21)
- `User-agent: *`: `Disallow: /backend/*`, `/profile/*`, `/employer/*` (با `Allow: /employer/landing`), `/assessors/signin`, `/assessor/*`, `/cv/*`, `/cdn-cgi/*`, `/my/*`, `/ats/*` (با `Allow: /ats/landing/`), `/image_builder/*`, `/assessments/result/*`, `/jobs/sokan_academy`, `/*?q=`, `/assessments/*/show`؛ `Allow: /` [OBSERVED].
- یک گروه صریح برای خزنده‌های AI (شامل GPTBot، ClaudeBot، PerplexityBot، Google-Extended و …) با همان قواعد و `Allow: /` [OBSERVED]. توجه: این یک سیگنال است، **مجوز حقوقی نیست**.
- `Sitemap: https://karboom.io/sitemap.xml` [OBSERVED].

### شرایط استفاده (`https://karboom.io/terms-and-conditions`, 2026-12-21)
- مالک در فوتر همین صفحه: «کاربوم محصولی دانش‌بنیان از شرکت توسعه سرمایه انسانی آریا سابین و دارای مجوز کاریابی الکترونیک از وزارت کار و رفاه اجتماعی» [OBSERVED].
- متن عمدتاً دربارهٔ مسئولیت، محرمانگی و قواعد کارفرما/کارجوست؛ از جمله: «شرکت باید پس از جذب نیرو فرصت شغلی مربوطه را غیرفعال کند» و در غیر این صورت «غیرفعال سازی خودکار فرصت شغلی پس از ۳۰ روز» [OBSERVED].
- **سیاست داده در این صفحه:** متن بدنه (۶٬۲۳۲ کاراکتر پس از حذف تگ‌ها) با جست‌وجوی کلیدواژه‌های `ربات`, `اسکریپت`, `استخراج`, `خزنده`, `bot`, `crawl`, `scrap`, `کپی` **هیچ بند صریحی نداشت** → `[UNKNOWN]`. یعنی نه مجوز و نه منع صریحی در این صفحه دیده نشد؛ ممکن است صفحهٔ دیگری («قوانین و مقررات» یا سند کارفرما) وجود داشته باشد که بررسی نشده است.

## C. سطوح عمومی
| سطح | آدرس | وضعیت | برچسب |
|---|---|---|---|
| Listing | `https://karboom.io/jobs` | 200؛ ۹۱ لینک آگهی + ۷۲ لینک دسته در HTML سرور | [OBSERVED] |
| دسته‌بندی | `https://karboom.io/jobs/<category-slug>` | لینک‌ها در `/jobs` دیده شد | [OBSERVED] |
| Detail | `https://karboom.io/jobs/<6-char-id>/<slug>` (نمونهٔ ID: `rxlely`) | 200؛ JSON-LD `JobPosting` + `BreadcrumbList` | [OBSERVED] |
| شرکت | `https://karboom.io/companies/<slug>/overview` | ساختار در sitemap-company | [OBSERVED] |
| Sitemap | `sitemap.xml` → `sitemap-jobs-0..2.xml`, `sitemap-blogs-0..1.xml`, `sitemap-company.xml`, `sitemap-other.xml` | 200 | [OBSERVED] |

## D. رفتار
- شناسهٔ پایدار: کد ۶ کاراکتری در URL (`rxlely`) [OBSERVED].
- صفحه‌بندی: در HTML `/jobs` لینک‌های صفحه بعد دیده شد؛ الگوی دقیق query (`?page=`؟) در این فاز تأیید نشد [INFERRED / UNKNOWN].
- ترتیب/تاریخچه/نرخ تغییر: [UNKNOWN].
- robots اجازهٔ دسترسی به `/*?q=` (جست‌وجوی query) را نمی‌دهد؛ کشف بهتر از sitemap-jobs است.

## E. ماتریس پوشش داده
| حوزه | منبع در Detail | نوع/یادداشت | برچسب |
|---|---|---|---|
| عنوان | `JobPosting.title` | str | [OBSERVED] |
| تاریخ انتشار | `JobPosting.datePosted` | str `YYYY-MM-DD HH:MM:SS` بدون offset | [OBSERVED] |
| مهلت/انقضا | `JobPosting.validThrough` | str `YYYY-MM-DD HH:MM:SSam/pm` | [OBSERVED] |
| شرح خلاصه | `JobPosting.description` | متن کوتاه (نوع همکاری/گروه شغلی) | [OBSERVED] |
| شرح کامل | `JobPosting.responsibilities` | HTML کدگذاری‌شده (entities) | [OBSERVED] |
| نوع همکاری | `JobPosting.employmentType` | **رشتهٔ JSON کدگذاری‌شده با HTML entities** (`cooperation_type: FULL_TIME`) → باید unescape و parse شود | [OBSERVED] |
| شرکت | `hiringOrganization{@type,name,logo}` | volumeٔ name/logo | [OBSERVED] |
| شهر | `jobLocation.address.addressLocality` | str (نمونه: تهران) | [OBSERVED] |
| استان | `jobLocation.address.addressRegion` | در نمونه خالی | [OBSERVED: خالی] |
| دستهٔ شغلی | `occupationalCategory` | str با جداکنندهٔ `/` | [OBSERVED] |
| صنعت | `industry` | در نمونه خالی | [OBSERVED: خالی] |
| URL | `JobPosting.url` | slug+id | [OBSERVED] |
| شناسه | `<id>` ۶ کاراکتری در URL | `rxlely` | [OBSERVED] |
| حقوق/salary | — | در بلاک نبود | [OBSERVED: غایب] |
| مهارت/سابقه/تحصیلات/مزایا/دورکاری | — | در بلاک نبود؛ احتمالاً در HTML بدون ساختار | [UNKNOWN] |

فیکسچر: `fixtures/karboom_ld.json`. **نکتهٔ parser:** بلاک JSON-LD با `json.loads` معمولی parse نمی‌شود (کاراکتر newline داخل رشتهٔ description → نیازمند `strict=False`)؛ ثانیه‌ها/تاریخ‌ها غیراستانداردند.

## F. سیاست جمع‌آوری پیشنهادی (در صورت تأیید)
کشف از `sitemap-jobs-*.xml`؛ در صورت نیاز listing HTML با نرخ محافظه‌کارانه (≤ ۱ درخواست/۲ ثانیه)؛ استخراج JSON-LD + Breadcrumb؛ پرهیز از مسیرهای Disallow و از `?q=`. توقف فوری روی 403/429.

## G. تصمیم، ریسک، هزینه
- مزیت [OBSERVED]: `JobPosting` JSON-LD روی Detail، sitemap اختصاصی آگهی/شرکت، شناسه‌های کوتاه و پایدار، robots صریح برای خزنده‌های AI روی مسیرهای عمومی.
- سیاست [UNKNOWN]: در صفحهٔ شرایط استفادهٔ بررسی‌شده بند صریح داده‌ای/ضدربات یافت نشد؛ تا روشن‌شدن سیاست داده، «Conditional» است نه Go.
- هزینهٔ مهندسی: کم–متوسط (JSON-LD + HTML listing).

## پرسش‌های باز
1. سیاست داده/جمع‌آوری کاربوم روشن نیست؛ آیا مدیر سند دیگری دارد یا مذاکره/مجوز لازم است؟
2. حجم تقریبی آگهی‌های فعال کاربوم برای اولویت‌بندی: در این فاز اندازه‌گیری نشد (نیازمند یک نمونه‌گیری کوچک مجاز).
# تحلیل منبع: IranTalent (ایران تلنت)

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

**دامنه canonical:** `https://www.irantalent.com` (پیش‌فرض EN؛ نسخهٔ FA زیر `/fa/`)
**آخرین مشاهده:** ۲۰۲۶-۱۲-۲۱ UTC | **پشتیبانی کد:** `app/scraper/irantalent.py` [REPO]
**نتیجه:** **Conditional با گرایش به No-go** — بند صریح «شخصی و غیرتجاری» در شرایط استفاده.

## A. هویت
- صفحهٔ اصلی: HTTP 200، ۴۰۰٬۰۰۰ بایت (سقف خواندن ما)، `lang="en"`, canonical `https://www.irantalent.com/`، عنوان شامل «IranTalent | Jobs in Iran» [OBSERVED].
- صفحهٔ اصلی ۴۷ لینک آگهی و `/en/jobs` ۳۲ لینک آگهی در HTML سرور داشت [OBSERVED] (شمارش لینک صفحه، نه کل آگهی‌های سایت).
- شرکت‌ها: `/en/company/<slug>` [OBSERVED]؛ نسخهٔ فارسی `/fa/...` و sitemap مستقل [OBSERVED].

## B. سیاست و دسترسی
### robots.txt (`https://www.irantalent.com/robots.txt`, 2026-12-21)
- گروه‌های خاص `LinkedInBot`, `TelegramBot`, `WhatsAppBot`: allow کردن `/result` و `/en/result` [OBSERVED].
- گروه `*`: `Disallow: /admin-panel/`, `*?*`, `*utm_*`, `*//*`, `*result`, `*jobs-search*`, `/*?keyword=`, `/*job-fair*`؛ Sitemap: `/sitemap.xml` و `/blog/sitemap.xml` [OBSERVED].
- **پیامد:** هر URL دارای query (صفحه‌بندی، فیلتر) تحت robots ممنوع است؛ در این فاز هیچ URL دارای query درخواست نشد.

### شرایط استفاده (`https://www.irantalent.com/en/terms-and-conditions`, 2026-12-21)
- سرویس «شخصی و غیرتجاری» توصیف شده و صریحاً گفته شده کاربران مجاز نیستند محتوای سایت را تغییر دهند، کپی کنند، توزیع کنند، منتقل کنند، نمایش دهند، اجرا کنند، بازتولید کنند یا منتشر کنند، مگر موارد صریحاً ذکرشده [DOC].
- مجوز کارفرما (ارسال آگهی و دسترسی به بانک رزومه) محدود به فرآیند استخدام است [DOC].
- حریم خصوصی: `https://www.irantalent.com/en/privacy-and-policy` (200) [OBSERVED].

## C. سطوح عمومی
| سطح | آدرس | وضعیت | برچسب |
|---|---|---|---|
| Listing | `/en/jobs` | 200؛ کارت آگهی در HTML سرور هست | [OBSERVED] |
| Detail | `/en/job/<slug>/<numeric-id>` (نمونه: `/en/job/horeca-sales-manager/189791`) | 200 | [OBSERVED] |
| Sitemap | `/sitemap.xml` → `/fa/sitemap.xml`, `/fa/job-filter/sitemap.xml`, `/fa/company/sitemap.xml` + معادل‌های `/en/...` | 200 | [OBSERVED] |
| JSON-LD | `JobPosting` در Detail | 200 | [OBSERVED] |
| فیلتر/جست‌وجو با query | `/jobs-search`, `?keyword=`, `?page=` | ممنوع در robots → تست نشد | [OBSERVED robots] |

### فیلدهای `JobPosting` مشاهده‌شده
`@context, @type, title, description, identifier{name,value}, datePosted, employmentType, hiringOrganization{name,sameAs,logo}, jobLocation{@type, address{@type,streetAddress,addressLocality,addressRegion,postalCode,addressCountry}}, baseSalary{}`
- `baseSalary` در نمونه **آبجکت خالی** بود (حقوق افشا نشده) [OBSERVED].
- `employmentType` متن (نمونه: Full-time) [OBSERVED]؛ `datePosted` تاریخ ISO [OBSERVED].
- فیکسچر: `fixtures/irantalent_ld.json`.

## D. رفتار
- شناسهٔ پایدار: عدد انتهایی URL (نمونه: 189791) [OBSERVED].
- صفحه‌بندی: از آنجا که `?page=` تحت `Disallow: *?*` است، تست نشد [UNKNOWN]؛ مسیر کشف بعدی sitemap است.
- ترتیب/آرشیو/نرخ تغییر: [UNKNOWN].

## E. ماتریس پوشش داده
| حوزه | مسیر | هدف | نوع | nullable | برچسب | fixture |
|---|---|---|---|---|---|---|
| عنوان | `JobPosting.title` | `job.title` | str, en | no | [OBSERVED] | ✓ |
| شناسه | `identifier.value` + URL | `job.source_external_id` | str/int | no | [OBSERVED] | ✓ |
| شرح | `description` | `job.description_html` | html | no | [OBSERVED] | ✓ |
| تاریخ انتشار | `datePosted` | `job.first_published_at` | date | yes | [OBSERVED] | ✓ |
| نوع همکاری | `employmentType` | `employment_type` | str | yes | [OBSERVED] | ✓ |
| شرکت | `hiringOrganization{name,sameAs,logo}` | `company` | obj | بعضی فیلدها | [OBSERVED] | ✓ |
| مکان | `jobLocation.address{...}` | `location` | obj; en | بعضی فیلدها | [OBSERVED] | ✓ |
| حقوق | `baseSalary` | `compensation` | obj (خالی) | بله | [OBSERVED: خالی] | ✓ |
| دسته‌بندی/صنعت | — | `category` | — | — | [UNKNOWN] | — |
| مهارت/سابقه/تحصیلات/مزایا | — | — | — | — | [UNKNOWN] | — |
| مهلت/انقضا (`validThrough`) | — | `expires_at` | — | — | [UNKNOWN — در نمونه نبود] | — |

JSON-LD فقیرتر از JobVision است؛ بخشی از فیلدها احتمالاً در HTML بدون ساختار است [INFERRED].

## F. سیاست جمع‌آوری پیشنهادی (فقط در صورت مجوز)
کشف از sitemap (`/en/sitemap.xml`, `/fa/sitemap.xml`)؛ پرهیز کامل از URLهای query؛ نرخ ≤ ۱ درخواست/۳ ثانیه؛ استخراج JSON-LD + تکمیل HTML. در نبود مجوز: هیچ جمع‌آوری تجاری.

## G. تصمیم، ریسک، هزینه
**Conditional (گرایش No-go):**
- مزیت [OBSERVED]: `JobPosting` JSON-LD، sitemap تفکیک‌شده fa/en برای آگهی و شرکت، URLهای خوانای slug+id، کارت آگهی در HTML سرور.
- مانع [DOC]: شرایط استفاده صریحاً غیرتجاری + منع کپی/توزیع/بازتولید.
- مانع فنی [OBSERVED]: `Disallow: *?*` → صفحه‌بندی/فیلتر با query ممنوع.
- هزینهٔ مهندسی: متوسط؛ فیلدهای کلیدی (حقوق، دسته، مهارت) در JSON-LD نیست.

## پرسش‌های باز
1. آیا مجوز کتبی/توافق با ایران تلنت وجود دارد؟ بدون آن توصیهٔ من توقف جمع‌آوری است.
2. هدف پوشش: کل بازار یا فقط آگهی‌های انگلیسی/شرکت‌های بین‌المللی؟
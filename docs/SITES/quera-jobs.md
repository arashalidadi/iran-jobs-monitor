# تحلیل منبع: Quera Jobs (کوئرا — مغناطیس)

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

**دامنه canonical:** `https://quera.org` | سطح شغلی: `https://quera.org/magnet/jobs`
**آخرین مشاهده:** ۲۰۲۶-۱۲-۲۱ UTC | **نتیجه:** **Conditional** — ساختار داده بسیار خوب (`JobPosting` با مهارت‌ها و `validThrough`)، اما سیاست داده روشن نیست و سطح شغلی روی جامعهٔ فنی متمرکز است.

## A. هویت
- صفحهٔ اصلی: HTTP 200، `lang="fa"`، عنوان «جامعه توسعه‌دهندگان ایران | Quera»، canonical `https://quera.org/`؛ JSON-LD `Organization`, `WebSite` [OBSERVED].
- سطح شغلی: `https://quera.org/magnet/jobs` — HTTP 200، عنوان «استخدام برنامه نویس | آگهی‌های استخدام برنامه نویس دی ۱۴۰۵ | Quera»، canonical `https://quera.org/magnet/jobs`، `FAQPage` در JSON-LD [OBSERVED].
- Detail: `https://quera.org/magnet/jobs/<short-id>` (نمونهٔ ID پنج‌کاراکتری مثل `dk6w6`)، عنوان صفحه شامل «Agile Project Manager & IT Sales در شرکت …» [OBSERVED].

## B. سیاست و دسترسی
### robots.txt (`https://quera.org/robots.txt`, 2026-12-21، ۲۰۰ بایت)
- `Disallow: /dashboard/`, `/billing/`, `/accounts/`, `/employer/`, `/course/`, `/r/`, `/college/campaign/`؛ `Sitemap: https://quera.org/sitemap.xml` [OBSERVED].
- مسیرهای `/magnet/jobs` و `/magnet/jobs/<id>` در robots بلاک نشده‌اند [OBSERVED].
- sitemap اصلی شامل `sitemap_careers.xml` است (اشاره در محتوا) [OBSERVED].

### شرایط استفاده (`https://quera.org/terms`, 2026-12-21)
- صفحه HTTP 200 (۲۷٬۴۱۰ بایت)؛ متن بدنهٔ قابل استخراج ~۱٬۸۲۰ کاراکتر و عمدتاً دربارهٔ قوانین مسابقات/پلتفرم است [OBSERVED].
- جست‌وجوی کلیدواژه‌های `ربات`, `اسکریپت`, `استخراج`, `خزنده`, `bot`, `crawl`, `scrap`, `کپی`, `تجاری` در متن بدنه **هیچ نتیجه‌ای نداشت** → بند داده/استخراج: `[UNKNOWN]` [OBSERVED: عدم یافتن].

## C. سطوح عمومی
| سطح | آدرس | وضعیت | برچسب |
|---|---|---|---|
| Listing | `/magnet/jobs` | 200؛ کارت‌های آگهی در HTML سرور (۳۲ لینک `/magnet/`)، عنوان «استخدام برنامه نویس» (دستهٔ پیش‌فرض) | [OBSERVED] |
| Detail | `/magnet/jobs/<short-id>` | 200؛ ۲۸۶٬۴۷۵ بایت؛ JSON-LD `JobPosting` + `PostalAddress` + `Place` | [OBSERVED] |
| Sitemap | `/sitemap.xml` (۵۲۹ بایت) شامل نقشهٔ careers | 200 | [OBSERVED] |
| JSON-LD در Detail | `JobPosting` (۲۸۶KB صفحه) | 200 | [OBSERVED] |

### کلیدهای `JobPosting` مشاهده‌شده
`title`, `description`, `datePosted` (رشتهٔ تاریخ کوتاه), `validThrough`, `employmentType`, `applicantLocationRequirements`, `hiringOrganization{name,sameAs,logo,description}`, `jobLocation{address{addressCountry,addressLocality}}`, `image`, `url`, `experienceRequirements`, `occupationalCategory`, `industry` (عدد), `skills[]`, `jobBenefits[]` [OBSERVED].
فیکسچر: `fixtures/quera_ld.json`.

## D. رفتار
- شناسهٔ پایدار: `<short-id>` پنج‌کاراکتری در URL (نمونه: `dk6w6`) [OBSERVED].
- صفحه‌بندی: در listing لینک صفحه‌بندی وجود دارد (تأیید الگو نشد) [INFERRED].
- حجم: تعداد کل آگهی‌ها در این فاز اندازه‌گیری نشد [UNKNOWN]؛ ماهیت جامعه فنی نشان می‌دهد پوشش «فنی/استارتاپی» است نه کل بازار [INFERRED].
- تاریخ انقضا: `validThrough` در JSON-LD موجود است [OBSERVED].
- ترتیب/آرشیو/نرخ تغییر: [UNKNOWN].

## E. ماتریس پوشش داده
| حوزه | منبع | برچسب | fixture |
|---|---|---|---|
| عنوان | `JobPosting.title` | [OBSERVED] | ✓ |
| شرح | `JobPosting.description` | [OBSERVED] | ✓ |
| تاریخ انتشار | `datePosted` | [OBSERVED] | ✓ |
| مهلت/انقضا | `validThrough` | [OBSERVED] | ✓ |
| نوع همکاری | `employmentType` | [OBSERVED] | ✓ |
| شرکت | `hiringOrganization{name,sameAs,logo,description}` | [OBSERVED] | ✓ |
| مکان | `jobLocation.address{addressCountry,addressLocality}` | [OBSERVED] | ✓ |
| حقوق | — | [UNKNOWN] (در فهرست کلیدها نبود) | — |
| مهارت‌ها | `skills[]` | [OBSERVED] | ✓ |
| مزایا | `jobBenefits[]` | [OBSERVED] | ✓ |
| سابقه | `experienceRequirements` | [OBSERVED] | ✓ |
| دستهٔ شغلی | `occupationalCategory`, `industry` (عدد) | [OBSERVED] | ✓ |
| دورکاری/محدودیت مکان | `applicantLocationRequirements` | [OBSERVED] | ✓ |
| URL | `url` | [OBSERVED] | ✓ |
| تحصیلات/زبان/جنسیت | — | [UNKNOWN] | — |

## F. سیاست جمع‌آوری پیشنهادی (در صورت تأیید)
- کشف از sitemap careers + listing `/magnet/jobs` (نرخ ≤ ۱ درخواست/۲ ثانیه).
- استخراج JSON-LD؛ مکمل HTML برای فیلدهای غایب.
- احترام به مسیرهای بلاک‌شدهٔ robots (`/employer/`, `/accounts/`, …).

## G. تصمیم، ریسک، هزینه
- مزیت [OBSERVED]: `JobPosting` با `skills`/`jobBenefits`/`validThrough` — کیفیت بالا برای آگهی‌های فنی.
- کاستی [INFERRED]: پوشش محدود به حوزهٔ فنی/کامیونیتی کوئرا؛ حقوق در JSON-LD نبود.
- سیاست [UNKNOWN]: شرایط استفادهٔ بررسی‌شده بند داده‌ای صریح نداشت.
- هزینهٔ مهندسی: کم (JSON-LD).
- تصمیم: **Conditional**.

## پرسش‌های باز
1. سیاست داده کوئرا برای آگهی‌های مغناطیس چیست؟ آیا سند جدا دارد؟
2. آیا برداشت آگهی‌های فنی برای هدف محصول کافی است یا پوشش کل بازار لازم است؟
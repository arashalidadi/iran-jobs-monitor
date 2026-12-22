# تحلیل منبع: Sheypoor (شیپور)

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

**دامنه canonical:** `https://www.sheypoor.com` | **آخرین مشاهده:** ۲۰۲۶-۱۲-۲۱ UTC
**نتیجه:** **Conditional (اولویت پایین)** — مشابه دیوار: دستهٔ استخدام و listing در HTML سرور، اما ساختار شغلی ندارد و صفحهٔ شرایط استفاده پیدا نشد (۴۰۴).

## A. هویت
- صفحهٔ اصلی: HTTP 200، ۲۷۲٬۸۴۳ بایت، `lang="fa"`، عنوان «شیپور - نیازمندی‌های رایگان خرید و فروش، استخدام و خدمات»، canonical `https://www.sheypoor.com/`؛ JSON-LD `Organization`, `WebSite`, `SearchAction`, `ContactPoint`, `PostalAddress` [OBSERVED].
- دستهٔ استخدام تهران: `https://www.sheypoor.com/s/tehran/jobs` — عنوان «جدیدترین آگهی‌های استخدام و کاریابی در تهران | شیپور» [OBSERVED].

## B. سیاست و دسترسی
### robots.txt (`https://www.sheypoor.com/robots.txt`, 2026-12-21، ۱۲۱ بایت)
```
User-agent: *
Disallow: /trumpet
Disallow: /session
Disallow: /search
Disallow: /pro
Disallow: /*
Allow: /s/*?page_num=
```
- پیامد: هر URL با query بلاک است **به‌جز** صفحه‌بندی `/s/*?page_num=` [OBSERVED].
- فیلترها/queryهای دیگر مجاز نیستند [OBSERVED].

### سیاست داده
- `https://www.sheypoor.com/terms` → HTTP 404 [OBSERVED].
- `https://www.sheypoor.com/faq` → 200 (۸۸٬۶۰۲ بایت) واجد بخش‌های عمومی؛ بند استخراج داده در نمونه ثبت نشد [OBSERVED].
- بند داده/استخراج: `[UNKNOWN]` (ویکی/لینک دقیق شرایط استفاده پیدا نشد).

## C. سطوح عمومی
| سطح | آدرس | وضعیت | برچسب |
|---|---|---|---|
| Listing دسته | `https://www.sheypoor.com/s/tehran/jobs` | 200؛ ۵۵ لینک آگهی `/v/` یکتا | [OBSERVED] |
| صفحهٔ بعد | `?page_num=2` (با `rel="next"` و `robots="noindex, follow"`) | در HTML اعلام شده | [OBSERVED] |
| Detail | `https://www.sheypoor.com/v/<slug>-<numeric-id>.html` (نمونه با ID 469799439) | 200؛ ۱۵۸٬۸۰۸ بایت | [OBSERVED] |
| JSON-LD Detail | `Organization`, `BreadcrumbList`, `ListItem`, `Thing` — **بدون `JobPosting`**؛ `Offer`/`Place` هم در آگهی دیده نشد (در این نمونه) | — | [OBSERVED] |
| Breadcrumb | `همه آگهی‌ها` → `استان تهران` → `تهران` → دسته (مثلاً «آشپز و نیروی خدماتی مرتبط») | — | [OBSERVED] |

## D. رفتار
- صفحه‌بندی: `page_num` یک‌ایندکس (next = 2) [OBSERVED].
- شناسهٔ پایدار: عدد انتهای URL (`469799439`) [OBSERVED].
- آرشیو/نرخ تغییر: [UNKNOWN].

## E. ماتریس پوشش داده
| حوزه | منبع | برچسب |
|---|---|---|
| عنوان آگهی | `<title>`/heading صفحه | [OBSERVED] |
| شهر/منطقه و مسیر دسته | Breadcrumb JSON-LD | [OBSERVED] |
| قیمت (اختیاری) | در بدنهٔ آگهی (نمونه: ذکر تومان) | [OBSERVED: متنی] / [UNKNOWN: ساخت‌یافته] |
| تاریخ انتشار | در عنوان آگهی (نمونه: «۱۱ آذر ۱۴۰۵») | [OBSERVED: متنی] |
| شرح/تماس/شرکت/نوع همکاری/سابقه/تحصیلات/مهارت/مزایا | — | [UNKNOWN] |
| `JobPosting` | ندارد | [OBSERVED] |

## F. سیاست جمع‌آوری پیشنهادی (در صورت تأیید)
- کشف از listing دسته/شهر با `page_num`؛ نرخ ≤ ۱ درخواست/۲–۳ ثانیه.
- پرهیز از هر query غیر از `page_num` (robots) و از `/search`, `/pro`, `/session`.
- استخراج از HTML (بدون JSON-LD شغلی) با confidence پایین.

## G. تصمیم، ریسک، هزینه
- مزیت [OBSERVED]: listing در HTML، Breadcrumb ساخت‌یافته برای شهر/دسته، صفحه‌بندی مجاز در robots.
- کاستی [OBSERVED]: بدون `JobPosting`، شرایط استفاده ۴۰۴، ساختار آگهی‌ها آزاد.
- هزینهٔ مهندسی: بالا نسبت به کیفیت داده.
- تصمیم: **Conditional — اولویت پایین**.

## پرسش‌های باز
1. آدرس دقیق شرایط استفاده/حریم خصوصی شیپور چیست؟
2. آیا آگهی‌های استخدامی شیپور برای محصول ارزش دارند یا فقط شرکت‌محور؟
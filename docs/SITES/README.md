# دفتر تحلیل منابع استخدام و بازار کار ایران

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

این پوشه مرجع تحلیل مستقل هر منبع است. پیش از نوشتن scraper یا انتخاب schema اختصاصی، باید هر پرونده با شواهد واقعی تکمیل شود. نام endpoint، فیلد، صفحه‌بندی، نرخ انتشار یا مجازبودن جمع‌آوری را حدس نزنید.

**وضعیت:** Phase 2 (تحلیل منابع) در ۲۰۲۶-۱۲-۲۱ UTC انجام شد. ۱۰ منبع اصلی با مشاهدات زنده و کم‌حجم بررسی شدند؛ گزارش جداسازی محیط در `../PHASE2_ISOLATION_AUDIT_FA.md`، ثبت خام درخواست‌ها در `OBSERVATION_LOG.md` و فیکسچرهای ساختاری sanitized در `fixtures/` است.

## وضعیت فعلی (خلاصهٔ Phase 2)

- هدف فعلی: داده‌پلتفرم تجاری و قابل‌گسترش برای داده‌های عمومیِ استخدام، آگهی، شرکت و اطلاعات مرتبط با بازار کار ایران.
- عدد **۷۸٬۶۵۶** آگهی JobVision، گزارش مدیر است و در این محیط مستقلاً از DB سرور تأیید نشده است. در مشاهدهٔ زندهٔ ۲۰۲۶-۱۲-۲۱، پاسخ `JobPost/List` مقدار `jobPostCount = 67,028` را برگرداند [OBSERVED]؛ این دو عدد معیار متفاوت دارند و هر دو ثبت شده‌اند. برای تحلیل منابع نیازی به دسترسی دیتابیس زنده نیست؛ در فاز حفظ/مهاجرت باید backup و تطبیق شود.
- دیتاست قدیمی JobVision و ۴۳ ستون آن scope فعلی نیست و نباید طراحی مدل سراسری را محدود کند.
- **production دست‌نخورده ماند**؛ stack توسعه هم اجرا نشد چون Compose فعلی با نام کانتینر و پورت 8050 با production تصادم دارد (جزئیات: `../PHASE2_ISOLATION_AUDIT_FA.md`).

## نتیجهٔ ارزیابی ۱۰ منبع

| منبع | دامنه | نتیجه | مانع اصلی | ارزش داده |
|---|---|---|---|---|
| [JobVision](jobvision.md) | `jobvision.ir` + `candidateapi.jobvision.ir` | **Conditional** | بند صریح Terms: منع استخراج برنام‌خوان/تجاری بدون مجوز کتبی [DOC]؛ robots هاست API فقط `JobPost/List` را allow می‌کند و `JobPost/Detail` را نه [OBSERVED] | بسیار بالا: ۴۰ کلید Detail، حقوق/مهارت/تحصیلات/مزایا، `jobPostCount=67,028` در لحظهٔ مشاهده |
| [Karboom](karboom.md) | `karboom.io` | **Conditional** | سیاست داده در صفحهٔ شرایط استفاده یافت نشد [UNKNOWN] | بالا: `JobPosting` JSON-LD، sitemap تفکیک‌شده jobs/company، ID کوتاه |
| [Quera Jobs](quera-jobs.md) | `quera.org/magnet/jobs` | **Conditional** | سیاست داده نامعلوم؛ پوشش محدود به جامعهٔ فنی | بالا برای آگهی‌های فنی: `JobPosting` + `skills`/`validThrough` |
| [IranTalent](irantalent.md) | `irantalent.com` | **Conditional (گرایش No-go)** | Terms: «شخصی و غیرتجاری» + منع کپی/توزیع/بازتولید [DOC]؛ robots `*?*` را بلاک می‌کند | متوسط: `JobPosting` ولی بدون حقوق/دسته/مهارت در JSON-LD |
| [E-estekhdam](e-estekhdam.md) | `e-estekhdam.com` | **Conditional (عملاً No-go)** | HTML سرور خالی (SPA کلاینتی)؛ سیاست داده یافت نشد؛ Crawl-delay ۵ برای برخی خزنده‌ها | نامعلوم؛ sitemap آگهی‌های تازه با شارد gz |
| [IranEstekhdam](iranestekhdam.md) | `iranestekhdam.ir` | **Conditional** | آگهی‌ها خبری/متنی بدون `JobPosting`؛ سیاست data یافت نشد؛ اسلاگ فارسی بدون ID عددی | متوسط: HTML سرور + sitemap ماهانه |
| [Daneshkar](daneshkar.md) | `daneshkar.net` | **Conditional (نامعلوم)** | آگهی در HTML سرور نیست؛ sitemap فقط دسته؛ سیاست data نامعلوم | نامعلوم |
| [Divar](divar.md) | `divar.ir` | **Conditional (اولویت پایین)** | بدون `JobPosting`/sitemap؛ سیاست data یافت نشد | آگهی‌های خدماتی/کارگری؛ ساختار آزاد |
| [Sheypoor](sheypoor.md) | `sheypoor.com` | **Conditional (اولویت پایین)** | بدون `JobPosting`؛ `/terms` → ۴۰۴؛ robots همهٔ queryها جز `page_num` را بلاک می‌کند | مشابه دیوار |
| [Jobinja](jobinja.md) | `jobinja.ir` | **No-go (مسدود)** | دیوار ضدبات ArvanCloud روی همهٔ مسیرها از جمله `robots.txt`؛ هیچ داده‌ای مشاهده نشد | نامعلوم |

### اولویت پیشنهادی برای فاز بعد (بر پایهٔ شواهد، نه حدس حجم)
1. **JobVision** — زیرساخت و غنای داده بهترین است؛ اما **پیش‌شرط ادامه، تصمیم مدیر دربارهٔ دو مانع سیاستی است** (Terms + robots مسیر Detail).
2. **Karboom** — `JobPosting` + sitemap؛ نیاز به روشن‌شدن سیاست داده.
3. **Quera Jobs** — `JobPosting` تمیز؛ دامنهٔ فنی محدود؛ نیاز به روشن‌شدن سیاست.
4. **IranTalent** — فنی قابل انجام ولی Terms صریحاً غیرتجاری → تا تعیین تکلیف حقوقی متوقف.
5. **IranEstekhdam** — HTML سرور + sitemap ماهانه، ولی استخراج متن آزاد و بدون ID عددی.
6. **E-estekhdam** — نیازمند کشف API یا رندر JS؛ هزینه بالا.
7. **Daneshkar** — نیازمند کشف API داخلی/نمونهٔ URL detail.
8. **Divar** و **Sheypoor** — حجم بازارگاهی بالا ولی دادهٔ شغلی ضعیف و سیاست نامعلوم.
9. **Jobinja** — تا دسترسی رسمی/مجاز، تعلیق.

## فهرست منابع و پرونده‌ها

| منبع | پرونده | آخرین مشاهده | تصمیم |
|---|---|---|---|
| JobVision | `jobvision.md` | 2026-12-21 | Conditional (تصمیم مدیر دربارهٔ سیاست لازم است) |
| Jobinja | `jobinja.md` | 2026-12-21 | No-go (مسدود) |
| IranTalent | `irantalent.md` | 2026-12-21 | Conditional / گرایش No-go |
| E-estekhdam | `e-estekhdam.md` | 2026-12-21 | Conditional (عملاً No-go فعلاً) |
| IranEstekhdam | `iranestekhdam.md` | 2026-12-21 | Conditional |
| Quera Jobs | `quera-jobs.md` | 2026-12-21 | Conditional |
| Karboom | `karboom.md` | 2026-12-21 | Conditional |
| Divar | `divar.md` | 2026-12-21 | Conditional (اولویت پایین) |
| Sheypoor | `sheypoor.md` | 2026-12-21 | Conditional (اولویت پایین) |
| Daneshkar | `daneshkar.md` | 2026-12-21 | Conditional (نامعلوم) |

منابع تکمیلیِ پیشنهادی: `CANDIDATES.md` (هیچ‌کدام در این فاز تست نشدند).

## قالب شواهد هر سایت

هر پرونده شامل این موارد است:
1. نام برند/مالک، دامنه canonical، زبان، دسته محصول و زمان بررسی.
2. Terms/robots/privacy و هر محدودیت/ممنوعیت مرتبط؛ دسترسی و مجازبودن جدا از امکان فنی ارزیابی شود.
3. روش قابل‌دسترسی: API عمومی، HTML، JSON-LD، sitemap؛ لینک/نمونه sanitized و hash/تاریخ.
4. Listing، detail، company/profile، pagination، filter، sort، تاریخچه و retention، هرکدام با شواهد مستقل.
5. ماتریس فیلد: نام خام، محل استخراج، نوع/واحد/زبان، nullability، برچسب شواهد و fixture.
6. سیاست crawl پیشنهادی: نرخ محافظه‌کارانه، بودجه دامنه، retry/backoff، شروط توقف و روش incremental.
7. کیفیت داده: شناسه پایدار، URL، repost، duplicate semantics، تاریخ‌ها، فیلدهای محلی، نمونه‌های ناقص.
8. نتیجه Go / Conditional / No-go؛ ریسک حقوقی/فنی؛ آزمون‌های لازم و connector roadmap.

### برچسب‌های شواهد (قاعدهٔ اجباری)
هر ادعا در پرونده‌ها یکی از این برچسب‌ها را دارد:
- `[OBSERVED]` — در مشاهدهٔ زندهٔ این فاز دیده شد (URL/زمان در `OBSERVATION_LOG.md`).
- `[DOC]` — از صفحهٔ رسمی شرایط استفاده/حریم خصوصی/robots.
- `[REPO]` — از کد یا اسناد همین مخزن.
- `[INFERRED]` — استنتاج صریح (نه واقعیت).
- `[UNKNOWN]` — بررسی نشده یا قابل تأیید نبود؛ **هیچ‌گاه با حدس پر نمی‌شود**.

## قاعده مهم

«تمام داده» یعنی تمام داده‌ای که عمومی، مرتبط، قابل‌دسترسی و مجاز به جمع‌آوری/نگهداری است؛ نه دور زدن login، paywall، CAPTCHA، rate-limit یا کنترل دسترسی. payloadهای خام و منبع نگهداری می‌شوند، اما داده حساس/شخصیِ نامرتبط جمع نمی‌شود. پشتیبانی از یک سایت تنها پس از تست listing و detail و انتشار پوشش واقعی تأیید می‌شود. robots.txt به‌تنهایی مجوز حقوقی نیست و «نبود بند منع» هم مجوز نیست؛ تصمیم تجاری نهایی با مدیر است.
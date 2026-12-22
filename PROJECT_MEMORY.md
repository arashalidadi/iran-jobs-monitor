# PROJECT MEMORY — iran-jobs-monitor
> **این فایل «حافظهٔ پروژه» است. هر مدل هوش مصنوعی (آنلاین یا روی سرور) قبل از هر کاری باید این فایل را بخواند تا کل کانتکست پروژه را به یاد بیاورد.**
> آخرین به‌روزرسانی: 2026-12-21

---

## 1) هدف پروژه (چه می‌خواهیم؟)

یک سامانهٔ نظارت و تحلیل **تمام سایت‌های کاریابی ایران** می‌سازیم:
- ردیابی ۱۰ سایت برتر کاریابی ایران: **JobVision (فعال/فاز ۱)** → Jobinja → IranTalent → جاب‌ایران → کارلنسر → پونیشا → رامس‌بازمارکت → جاب‌نیکو → استخدام‌یار → دیجی‌کار (ترتیب تقریبی، قابل تغییر)
- **همهٔ آگهی‌ها** با **همهٔ جزئیات** (مهارت‌ها، حقوق، دسته‌بندی، شرح کامل، تاریخ انتشار، مهلت) به‌صورت **ساختاریافته** در دیتابیس
- **تشخیص لحظه‌ای/روزانهٔ آگهی جدید**: اسکنر چند بار در روز جدیدترین آگهی‌ها را می‌گیرد و هر آگهی ناشناخته را فوراً با جزئیات کامل ذخیره می‌کند (انتظار: کمتر از ۴۰ آگهی جدید در روز به‌ازای هر سایت)
- **داشبورد آنالیز زندهٔ حرفه‌ای** (Dash/Plotly، RTL، فونت وزیرمتن): KPI + نمودارهای Bar/Donut/Line/Pie/Scatter + جدول آخرین آگهی‌ها
- **داده‌های چندساله** برای تحلیل‌های آیندهٔ بازار کار ایران (روند، حقوق، مهارت‌های پرتقاضا)
- اجرای کاملاً **Dockerized** روی سرور مشترک (نباید با سرویس‌های دیگر سرور تداخل کند)

## 2) جای پروژه‌ها

| محیط | مسیر | توضیح |
|---|---|---|
| GitHub | `https://github.com/arashalidadi/iran-jobs-monitor` | منبع اصلی (main) |
| سرور | `/home/duna/iran-jobs-monitor` | کلون روی سرور؛ اجرا با docker compose |
| سرور (اتصال) | IP `2.26.0.137`، کاربر `duna` | ⚠️ پسورد در ریپو ذخیره نمی‌شود؛ کاربر از طریق چت می‌دهد. `ssh duna@2.26.0.137` |
| سرور دیتا | `/home/duna/iran-jobs-monitor/data/` | فایل SQLite (volume داکر) — **بکاپ روزانه لازم** |

**قانون طلایی سرور:** روی سرور سرویس‌های دیگر (mailcow، ERP، یک سایت و…) در حال اجراست. قبل از هر تغییری: پورت آزاد را چک کن، فقط داخل پوشهٔ پروژه کار کن، از `docker compose` استفاده کن (نه نصب سیستمی)، و هیچ سرویس موجودی را دست نزن.

## 3) معماری و تصمیم‌های کلیدی (چرا این‌طوری؟)

```
┌──────────────────────────────────────────────────────────────┐
│  Scheduler (APScheduler داخل کانتینر scheduler)              │
│  هر روز ساعت 6/12/18/22 Tehran (در .env: SCRAPE_CRON_HOURS)  │
│  └─► pipeline.run_site("jobvision")                          │
│        1. List API → ۳۰ آگهی آخر × صفحات                     │
│        2. آگهی‌های ناشناخته → Detail API → ذخیرهٔ کامل        │
│        3. بعد از ۱۵۰ آگهی پشت‌سرهمِ شناخته → توقف (KNOWN_STOP)│
│        4. آگهی‌های غایب از لیستِ دیده‌شده → is_active=False   │
│        5. اگر List API 500/403/429 یا خالی → تفاضل سایت‌مپ    │
│  └─► backfill (فقط بار اول): sitemap ۶۷هزار شناسه →            │
│        ساخت رکورد اسکلتی؛ سپس fill_details به‌تدریج غنی می‌کند │
└──────────────┬───────────────────────────────────────────────┘
               ▼
   SQLite (WAL) در ./data/jobs.db   ← یک فایل، volume داکر
               ▲
┌──────────────┴───────────────────────────────────────────────┐
│  Dashboard (Dash + Plotly، کانتینر dashboard، پورت 8050)      │
│  هر رفرش مستقیم از DB می‌خواند ← آگهی جدید بلافاصله دیده می‌شود│
│  نمودارها فقط از رکوردهای تکمیل‌شده (بدون placeholder «؟»)     │
└──────────────────────────────────────────────────────────────┘
```

- **الگوی پلاگین:** هر سایت = یک کلاس `Scraper` در `app/scraper/<site>.py` + یک خط در `SCRAPERS` (رجیستری در `app/scraper/__init__.py`). افزودن سایت جدید چیزی جز این لازم ندارد.
- **استحکام در برابر تغییر API:** همهٔ فیلدها با توابع `find_by_keys()`، `g()`، `to_str()`، `to_float()` از `base.py` با نام‌های جایگزین استخراج می‌شوند + سنگر `_clean_field` در پایپ‌لاین + کل JSON خام در ستون `raw_json` ذخیره می‌شود تا هیچ داده‌ای از دست نرود.
- **مسیر افزایشی دوگانه:** `run_site` اول List API را می‌آزماید؛ در 500/403/429 یا پاسخ خالیِ صفحهٔ اول، خودکار به `_sitemap_incremental` (تفاضل شناسه‌های سایت‌مپ با دیتابیس) سوئیچ می‌کند — سایت‌مپ فقط ۲ درخواست gzip است و هرگز محدود نمی‌شود.
- **قانون «بدون محاسبهٔ ذهنی»:** هر محاسبه/تحلیل با پایتون روی دیتابیس انجام شود، نه حدس.
- **SQLite برای شروع، PostgreSQL آماده برای رشد:** `DATABASE_URL` در `.env` فقط URL را عوض کن (SQLAlchemy 2.0). SQLite با WAL هم‌زمان خواندن داشبورد + نوشتن اسچدولر را پوشش می‌دهد.
- **بدون کش میانی:** داشبورد مستقیم از دیتابیس می‌خواند.

## 4) نقشهٔ فایل‌ها

```
iran-jobs-monitor/
├── config.py                  # تنظیمات مرکزی (از .env می‌خواند)
├── .env.example               # قالب تنظیمات → روی سرور کپی به .env
├── requirements.txt           # وابستگی‌ها
├── Dockerfile                 # ایمیج پایتون 3.11-slim
├── docker-compose.yml         # سرویس dashboard (8050) + scheduler + volume ./data + محدودیت منابع
├── README.md                  # معرفی + شروع سریع
├── PROJECT_MEMORY.md          # همین فایل — حافظهٔ پروژه
├── docs/
│   ├── PROJECT_GOALS.md       # سند اهداف نسخه ۲.۱ — مرجع اهداف؛ بخش ۷: سیاست دو خطی + مسیر سریع دانشجویی
│   ├── STUDENT_DATASET_MAPPING.csv  # نگاشت تأییدشدهٔ ۴۳ ستون دیتاست قدیمی → دیتابیس جدید
│   ├── PLAN.md                # نقشهٔ راه فاز ۰ تا ۵ (تا ۱۰ سایت)
│   ├── DASHBOARD.md           # مستند کامل داشبورد (هر کارت و نمودار)
│   ├── DEPLOY.md              # راهنمای استقرار (systemd/docker/nginx/عیب‌یابی)
│   └── AGENT_RUNBOOK.md       # دستورالعمل عملیاتی مدل هوش مصنوعی
├── app/
│   ├── database.py            # engine + WAL + sessionmaker + init_db()
│   ├── models.py              # JobPost (۲۰+ ستون) + ScrapeRun (لاگ اجرا)
│   ├── pipeline.py            # run_site (با fallback) / _sitemap_incremental / run_backfill / _clean_field
│   ├── scheduler.py           # APScheduler روزانه (minute=2)
│   ├── scraper/
│   │   ├── base.py            # BaseScraper + g()/find_by_keys()/to_str()/to_float()/parse_salary/parse_date/html_to_text
│   │   ├── jobvision.py       # اسکرپر JobVision (List/Detail/sitemap gzip)
│   │   └── __init__.py        # SCRAPERS = {"jobvision": JobVisionScraper, ...}
│   └── dashboard/app.py       # داشبورد Dash (RTL، دارک، وزیرمتن، Interval رفرش، فیلتر _filled)
├── scripts/
│   ├── init_db.py             # ساخت جداول
│   ├── scrape_once.py         # اجرای دستی یک‌باره (--site --backfill --limit --no-details)
│   ├── fill_details.py        # تکمیل تدریجی جزئیات رکوردهای اسکلتی (title='؟'، 404=حذف‌شده)
│   └── import_data.py         # ایمپورت CSV/XLSXهای تحلیل قدیمی
└── data/                      # jobs.db (حجم بالا → gitignore)
```

## 5) ستون‌های اصلی جدول `job_posts`

`id, site, source_id (unique با site), url, title, company_name, company_logo_url, province, city, job_type, work_mode, experience_level, category, salary_min, salary_max, salary_text, skills (JSON), description (متن ساده‌شده), posted_at, deadline, is_active, first_seen_at, last_seen_at, raw_json`
+ جدول `scrape_runs`: لاگ هر اجرا (شروع/پایان/تعداد جدید/خطاها).

**نکتهٔ placeholder:** رکوردهای اسکلتی بک‌فیل با `title='؟'` شروع می‌شوند؛ `scripts/fill_details.py` آن‌ها را جدیدترین‌اول غنی می‌کند. برای شمارش «تکمیل‌شده» از `title != '؟'` استفاده کن.

## 6) APIهای JobVision (ساختار تأییدشدهٔ زنده ۲۰۲۶-۱۲)

- **لیست:** `POST https://candidateapi.jobvision.ir/api/v1/JobPost/List`
  payload: `{"pageSize":30,"requestedPage":1,"sortBy":0,"searchTimeRange":0,"keyword":"","searchId":null}` → `data.jobPosts[]`, `data.totalCount` (sortBy=0 = جدیدترین)
  ⚠️ **حساس به burst** — صفحه‌بندی عمیق/تست پشت‌سرهم → پاسخ 500 یا `isSuccess:false` موقت. با delay ۱.۵s مشکلی نیست؛ fallback سایت‌مپ هم پوشش می‌دهد.
- **جزئیات:** `GET https://candidateapi.jobvision.ir/api/v1/JobPost/Detail?jobPostId={id}`
  ساختار واقعی: `location{province{titleFa}, city{titleFa}}`، `workType.titleFa`، `seniorityLevel.titleFa`، `salary{min,max,titleFa}` (میلیون تومان)، `industry.title`، `jobCategories[].titleFa`، `activationTime.date`، `expireTime.date`، `skills[]`، `description` (HTML)، `isRemote`، `company{name|titleFa,...}`؛ **HTTP 404 = اگهی حذف‌شده**
- **سایت‌مپ:** `GET https://jobvision.ir/sitemap.xml` (index) → فایل‌های `jobposts-1.xml.gz`, `jobposts-2.xml.gz` (**gzip**) → ~۶۷k+ شناسه یکتا (الگوی URL: `/jobs/{id}/{slug}`؛ هر entry سه `<loc>` دارد: اصلی + ۲ تصویر)
- Headers مرورگر لازم است؛ بین درخواست‌ها تأخیر `SCRAPE_DELAY_SECONDS` (پیش‌فرض ۱.۵s).

## 7) وضعیت فعلی و کارهای انجام‌شده

- [x] کد کامل فاز ۱ (فقط JobVision) در گیت‌هاب `main` — آخرین کامیت: 15876cb
- [x] استقرار روی سرور `/home/duna/iran-jobs-monitor` با docker compose (پورت 8050) — کانتینرهای `jobs-dashboard` و `jobs-scheduler` با محدودیت منابع (1g/0.8cpu و 512m/0.5cpu) و healthcheck
- [x] **بک‌فیل اسکلتی کامل: ۶۷٬۰۰۳ رکورد** + رشد مستمر با مکانیزم تفاضل سایت‌مپ (۲۰۲۶-۱۲-۰۸: ~۶۸.۵k)
- [x] `fill_details` در پس‌زمینه می‌چرخد و رکوردها را جدیدترین‌اول غنی می‌کند (~۲ ثانیه/رکورد؛ پیشرفت زنده: `COUNT(title != '؟')`)
- [x] داشبورد روی `http://2.26.0.137:8050` — نمودارها/جدول فقط از رکوردهای تکمیل‌شده + کارت KPI «اگهی با جزئیات کامل»
- [x] اسچدولر فعال؛ **مسیر افزایشی دوگانه** تأییدشده با run 8 (+۱.۵k اگهی جدید از تفاضل سایت‌مپ)
- [x] اگهی‌های حذف‌شده (404) به‌صورت `is_active=False` + `fillStatus='deleted'` علامت می‌خورند — هرگز فرآیند را متوقف نمی‌کنند
- [x] **دیتاست قدیمی پروژه دانشجویی شناسایی و تحلیل شد (۲۰۲۶-۱۲-۰۹):** منبع = HuggingFace `JobVision/JobVision_Jobposts_Dataset` (CSV، ۳۶۴٬۸۳۸ رکورد، دقیقاً ۴۳ ستون = ۳۰ ستون آگهی + ۱۳ ستون شرکت، بازه ۲۰۲۲-۰۳ تا ۲۰۲۴-۰۳). نگاشت کامل در `docs/STUDENT_DATASET_MAPPING.csv` — نتیجه: ۸ ستون مستقیم + ۱۶ ستون از `raw_json` + ۶ ستون مشتق (مجموع ۷۰٪ همین حالا قابل تولید) + ۱۳ ستون با غنی‌سازی شرکت‌ها. سند اهداف به نسخه ۲.۱ ارتقا یافت (بخش ۷: سیاست دو خطی — هیچ‌چیز متوقف نمی‌شود — + مسیر سریع دانشجویی با ددلاین ~۱-۲ هفته).
- [ ] پایش تا اتمام fill_details؛ سپس انتظار: روزانه ده‌ها آگهی جدید در اجراهای زمان‌بندی‌شده
- [ ] برقراری بکاپ روزانه دیتابیس (cron — نیاز به هماهنگی کاربر چون crontab بیرون از پوشهٔ پروژه است)

**مشکلات حل‌شده در مسیر (برای مراجعهٔ آینده):**
1. سایت‌مپ قدیمی 404 شد → ساختار جدید: index + فایل‌های gzip (کد با شناسایی `\x1f\x8b` هم تشخیص می‌دهد)
2. `company.name` در Detail API شیء است نه رشته → `to_str()` در base.py + سنگر `_clean_field` در پایپ‌لاین
3. کلیدهای واقعی Detail: `location`(مفرد)، `workType`، `seniorityLevel`، `salary{min,max,titleFa}`، `activationTime/expireTime` → همه در اسکرپر پوشش داده شد
4. عنوان «؟» placeholder توسط `_apply_detail` بازنویسی نمی‌شد → استثنای title اضافه شد
5. List API نسبت به burst حساس است (500 می‌دهد) → **مسیر جایگزین تفاضل سایت‌مپ** در `run_site` تعبیه شد
6. نمودارهای داشبورد با ۶۳k رکورد «نامشخص» مخدوش می‌شدند → فیلتر `_filled()` و کارت KPI جدید
7. **List API با payload قدیمی همیشه 500 می‌داد** (`searchTimeRange: 0`) → fallback دائمی به سایت‌مپ و «۰ اگهی جدید» برای چند روز (سایت‌مپ جدیدترین اگهی‌ها را ندارد). راه‌حل: حذف کلید `searchTimeRange` + خواندن `jobPostCount` به‌جای `totalCount` (نام فیلد عوض شده). تست زنده: اجرای زمان‌بندی‌شده ۲۸ صفحه / ۴۸۹ اگهی جدید با جزئیات کامل.
8. **داشبورد با OOM کشته می‌شد** (RestartCount≈۱۹۰، exit ۱۳۷، محدودیت ۱GB): `db.query(JobPost).all()` کل `raw_json` (~۸KB × ۳۳k) و `description` را در حافظه می‌ریخت و چون تمام UI داخل callback است صفحه کاملاً خالی می‌ماند (هر ۳۰۰s رفرش → OOM → restart). راه‌حل: `load_only(*light_columns)`؛ اکنون رندر ۶.۸ ثانیه و ۲۴۳–۳۳۰MB از ۱GB.
9. **«database is locked»** با دو نویسندهٔ هم‌زمان (fill_details + اجرای زمان‌بندی‌شده) → کل اجرا با OperationalError ساقط می‌شد. راه‌حل: `busy_timeout=30000` + `connect_args={"timeout": 30}` در `app/database.py`.
10. **`company_logo_url` صفر بود**: اسکرپر `company.logo` را می‌خواند ولی Detail API نامش `logoUrl` است (رفع در جریان غنی‌سازی شرکت‌ها).

## 8) کارهای بعدی (Backlog به‌ترتیب)

0. **مسیر سریع دانشجویی (ددلاین ~۱-۲ هفته) — طبق `docs/PROJECT_GOALS.md` §7-۲:** غنی‌سازی شرکت‌ها (کش سبک `company_cache`) + `scripts/export_student_dataset.py` + خروجی v1 با ۴۳ ستون قدیمی + گزارش پوشش؛ پایپ‌لاین فعلی در تمام مدت روشن می‌ماند (سیاست دو خطی).
   - **بازبینی زنده ۲۰۲۶-۱۲-۱۱ — از ۱۳ ستون شرکت، ۹ ستون همین حالا در `raw_json.company` هست:** اندازه Fa+En (۱۰۰٪)، صنعت شرکت Fa+En (۱۰۰٪)، نوع مالکیت Fa+En (۷۴٪)، نوع فعالیت Fa+En (۷۳٪)، سال تأسیس (۶۷٪). پس جدول/کش شرکت‌ها فقط برای **۴ ستون** (استان/شهر شرکت) لازم است، نه ۱۳.
   - **endpoint کمپانی (نام دقیق، تست‌شده):** `GET https://candidateapi.jobvision.ir/api/v1/Company/Details?companyId={id}` → `provinceFa/En`, `cityFa/En`, `companySize`, `companyOwnership`, `companyType`, `industries[]`, `establishmentYear`, `logoLink`, `jobPostCount`. ⚠️ فقط `Company/Details` (جمع)؛ `Company/Detail`/`Profile`/`GetCompany` همه ۴۰۴ دادند. شناسه‌ها از `sitemap/companies-1|2.xml.gz` → **۵۴٬۳۷۴** شناسه.
   - **۳ اصلاح در نگاشت `STUDENT_DATASET_MAPPING.csv`:** (الف) `RequiredExperienceYears` در Detail همیشه `null` است؛ فقط در List API زیر `properties.requiredRelatedExperienceYears` می‌آید → باید props پاسخ لیست هم ذخیره شود. (ب) `RequiredRelatedExperienceInThisIndustry` و `PriorityWithLocalCandidate` در API عمومی فعلی (Detail/List/صفحهٔ اگهی) پیدا نشد → طبق قرارداد خالی بماند، جعل نشود. (ج) `IsRemote`/`IsInternship`/`HasDisabilitySupport` بولی‌اند، نه رشته.
   - **شکل واقعی فیلدهای تودرتو:** `softwareRequirements = [{software:{titleFa,titleEn}, skill:{titleFa,titleEn}}]`، `languageRequirements = [{language:{...}, skill:{...}}]`، `academicRequirements` → استخراج‌گر باید همین شکل را بخواند (نه `titleFa` سطح اول) وگرنه ۰٪ می‌دهد.
   - **پرشدگی سنجیده‌شده روی ۳۰۰۰ رکورد آخر (بدون اسکرپ مجدد):** ۱۰۰٪ = عنوان/جنسیت/نوع همکاری Fa+En/دستهٔ اصلی/صنعت Fa+En/ساعات کاری/ماه انتشار؛ ۹۹.۹٪ استان Fa+En؛ ۸۴٪ مزایا Fa+En؛ ۵۵.۹٪ حقوق؛ ~۵۰٪ سن؛ ۳۸.۶٪ پایان خدمت؛ ۱۴.۲٪ دسته‌های فرعی.
   - **دادهٔ قدیمی بازتولیدشدنی نیست:** ۳۶۴٬۸۳۸ ردیف ۲۰۲۲–۲۰۲۴ از سایت حذف شده‌اند؛ فقط «همان ستون‌ها» از دادهٔ تازه ساخته می‌شود.فایل قدیمی روی دیسک هست: `/home/duna/Downloads/dataAnalysis/jobvision-labor-market/data/JobVision_Jobposts_Dataset.csv` (تأیید: دقیقاً ۳۶۴٬۸۳۸ ردیف).
1. **مانیتورینگ پایداری:** چک روزانهٔ `scrape_runs` برای خطاها؛ اگر خطای 500/429/403 دیدی `SCRAPE_DELAY_SECONDS` را بالا ببر.
2. **فاز ۲ — Jobinja:** سایت‌مپ/دیتاسِت عمومی را پیدا کن، کلاس `JobinjaScraper` بساز، در `SCRAPERS` ثبت کن، تست `--site jobinja --limit 20`.
3. **فاز ۳ — IranTalent** (احتمالاً نیاز به هندل‌کردن صفحات HTML دارد).
4. **داشبورد:** صفحهٔ مقایسهٔ بین‌سایتی، نمودار مهارت‌های پرتقاضا (Top-N از skills)، فیلتر شهر/دسته.
5. **بکاپ:** cron روی سرور: `sqlite3 data/jobs.db ".backup data/backup-$(date +%F).db"` + نگه‌داشتن ۱۴ نسخه.
6. **اختیاری:** تبدیل به PostgreSQL وقتی مجموع آگهی‌ها > چند میلیون.

## 9) دستورهای روزمره (روی سرور)

```bash
cd /home/duna/iran-jobs-monitor
docker compose ps                    # وضعیت
docker compose logs -f scheduler     # لاگ جمع‌آوری
docker compose exec scheduler python -m scripts.scrape_once --site jobvision   # جمع‌آوری دستی (با fallback خودکار)
docker compose exec -d scheduler sh -c 'python -m scripts.fill_details --site jobvision > /tmp/fill_details.log 2>&1'   # ادامهٔ غنی‌سازی
docker compose exec dashboard python -c "from app.database import SessionLocal; from app.models import JobPost; s=SessionLocal(); print('jobs:', s.query(JobPost).count(), '| filled:', s.query(JobPost).filter(JobPost.title != '؟').count())"
git pull origin main && docker compose up -d --build   # آپدیت بعد از پوش جدید
```

## 10) قواعد کدنویسی

- زبان رابط کاربری: **فارسی، RTL**؛ کامنت‌های کد: انگلیسی ساده.
- هیچ پسورد/توکنی در کد یا ریپو — همه در `.env` (gitignore شده).
- تغییر مدل دیتابیس → migration دستی ساده یا ستون‌های nullable جدید؛ هرگز ستون را حذف نکن (دادهٔ تاریخی).
- بعد از هر تغییر قابل‌توجه، همین فایل + `docs/AGENT_RUNBOOK.md` را به‌روز کن (تاریخ امروز را بنویس).

## 11) نکات مهم محیطی

- سرور مشترک است: قبل از bind پورت جدید `ss -tlnp | grep <port>` بزن. پورت‌های پروژه: **8050** (dashboard). پورت دیگر اشغال نکن مگر با هماهنگی.
- منابع را محدود کن: در compose حافظه/CPU محدود شده؛ عمداً تک‌فرآیندی سبک اجرا می‌کنیم.
- اگر فایروال سرور پورت 8050 را نمی‌بندد، از nginx موجود روی سرور برای proxy استفاده کن (در `docs/DEPLOY.md`).
- فایروال/پورت 8050 از بیرون: اگر کاربر نتوانست باز کند، از طریق پنل میزبان/فایروال سرور باز شود یا nginx proxy تنظیم گردد.

## 12) Phase 2 — تحلیل منابع (۲۰۲۶-۱۲-۲۱) و قانون محیط ایزوله

**سیاست محیط (سند مرجع: `docs/AGENT_PHASE2_SERVER_POLICY_FA.md`):**
- مسیر توسعهٔ agent: `/home/duna/iran-jobs-monitor-dev` روی شاخهٔ `arena/c7ff8990-iran-jobs-monitor`. مسیر production (`/home/duna/iran-jobs-monitor`, `main`) فقط‌خواندنی است — هیچ stop/restart/build/recreate/pull/deploy و هیچ دست‌زدن به کانتینرها/پورت 8050/داده/تنظیمات آن.
- ثبت‌شده در `docs/PHASE2_ISOLATION_AUDIT_FA.md`: در زمان بررسی، `docker-compose.yml` توسعه همان نام کانتینر (`jobs-dashboard`, `jobs-scheduler`) و پورت 8050 را دارد → تصادم با production. بنابراین **stack توسعه اجرا نشد**؛ تا ساخت Compose جدا (نام/پروژهٔ مجزا، `127.0.0.1:8051`، بدون scheduler) اجرای هر docker در dev ممنوع است. scheduler/crawler در dev اجرا نشد.
- `docs/AGENT_RUNBOOK.md` با یک بلوک اولویت‌دار به‌روز شد تا دستورهای مبتنی بر `/home/duna/iran-jobs-monitor` را فقط برای عملیات تولیدی با تأیید مدیر معتبر بداند.

**نتیجهٔ تحلیل ۱۰ منبع (تفصیل در `docs/SITES/*.md`, لاگ خام در `docs/SITES/OBSERVATION_LOG.md`, فیکسچرها در `docs/SITES/fixtures/`):**
- جدول تصمیم در `docs/SITES/README.md` § «نتیجهٔ ارزیابی ۱۰ منبع» ثبت شد؛ خلاصه: JobVision/Karboom/Quera/IranTalent/IranEstekhdam/E-estekhdam/Daneshkar/Divar/Sheypoor → **Conditional**؛ Jobinja → **No-go (دیوار ضدبات ArvanCloud)**.
- دو مانع سیاستی که ادامهٔ جمع‌آوری JobVision را مشروط به تصمیم مدیر می‌کند: (۱) بند Terms دربارهٔ استخراج برنام‌خوان/تجاری بدون مجوز کتبی؛ (۲) `robots.txt` هاست `candidateapi` فقط `/api/v1/JobPost/List` را allow و بقیه را disallow می‌کند (از جمله `JobPost/Detail`).
- `jobPostCount` در پاسخ زندهٔ List = 67,028 [OBSERVED]؛ هر دو عدد 67k و عدد گزارش مدیر (~78.6k) در README ثبت شد؛ هیچ‌کدام اکنون مبنای تصمیم مهندسی نیست.
- برچسب‌های اجباری شواهد: `[OBSERVED]`/`[DOC]`/`[REPO]`/`[INFERRED]`/`[UNKNOWN]` — هر `[UNKNOWN]` باید بدون حدس بماند. `docs/SITES/CANDIDATES.md` فهرست منابع تکمیلی تست‌نشده است.
- گام بعدی بلاک‌شده: تصمیم مدیر دربارهٔ سیاست دادهٔ JobVision (و Karboom/Quera) پیش از نوشتن هر scraper. پله‌های ۲–۴ بخش ۸ («Jobinja», «IranTalent») با تصمیم جدول جدید جایگزین شده‌اند.

**stack توسعهٔ ایزوله (پس از مجوز مدیر، ۲۰۲۶-۱۲-۲۱) — `docs/PHASE2_DEV_STACK_AUDIT_FA.md`:**
- `docker-compose.dev.yml` ساخته شد: project `iran-jobs-monitor-dev`، شبکه `iran-jobs-monitor-dev-network`، volume `iran-jobs-monitor-dev-data`→`/app/data-dev`، image `iran-jobs-monitor-dev-dashboard:local`، فقط یک سرویس `dashboard` با `container_name: jobs-dev-dashboard`، bind `127.0.0.1:8051`، بدون `env_file` و بدون scheduler/crawler.
- DB توسعه `sqlite:////app/data-dev/jobs-dev.db` با گارد دوگانه در `scripts/seed_dev_fixture.py` (`DEV_STACK=1` + پیشوند مسیر)؛ ۲۴ رکورد ساختگی `site="fixture"` و یک `ScrapeRun(status="success")`. `data-dev/` در `.gitignore`.
- اجرا شد: `jobs-dev-dashboard` healthy روی `127.0.0.1:8051` (فقط loopback)، رندر با مرورگر تأیید شد (KPI/نمودارها/جدول با دادهٔ fixture). `jobs-dashboard` و `jobs-scheduler` production دست‌نخورده (Up 10 days, `0.0.0.0:8050`, healthy). firewall باز نشد.
- هیچ ingest/crawler/migration/تغییر production اجرا نشد. تصمیم‌های مجوز JobVision/Karboom/Quera همچنان باز و ingest ممنوع است.

## 13) Phase 3-طرح — معماری چندمنبعی و اختلاف زمان (۲۰۲۶-۱۲-۲۲ UTC؛ ساعت سیستم)

**اختلاف زمان (ADR-000):**
- `date -u` = `Tue Dec 22 00:44 UTC 2026`؛ `timedatectl`: NTP active، `System clock synchronized: yes`، Timezone `Etc/UTC`.
- تاریخ مرجع اسناد پروژه: ۱۴ دسامبر ۲۰۲۶ (`PROJECT_GOALS.md`، `ARCHITECTURE_AUDIT_PROPOSAL_FA.md`، `PLATFORM_AND_PHASE_ROADMAP_FA.md`). commitها: `cb01243` 2026-12-11 (main/prod)، `3af98c1` 2026-12-17، `0263b95` 2026-12-21، `5f3ab3d` 2026-12-21، `cd7e222` 2026-12-21. کانتینر prod از 2026-12-11، dev از 2026-12-21.
- اختلاف ۷–۸ روزه حل نشد؛ ساعت تغییر نکرد؛ همهٔ شواهد زندهٔ `docs/SITES/*` و `OBSERVATION_LOG.md` با بنر `PROVISIONAL` علامت خوردند (`docs/ADR/ADR-000-...`). زمان‌ها UTC ثبت می‌شوند و بازنویسی نمی‌شوند.

**ADR/ERD پیشنهادی (وضعیت Proposed — هیچ schema/کد/DB تغییر نکرد):**
- `docs/ADR/ADR-001-multisource-data-model.md`: لایه‌های Source → RawPayload (sha256، فشرده، تغییرناپذیر) → Observation (زمان‌دار، parser_version، parsed_jsonb، data_origin) → Job/Company نرمال‌شده؛ JobSnapshot، JobLifecycleEvent، JobFieldProvenance، CompanyRecord، جداول ابعاد (Location/Skill/Category/Benefit) و JobCluster/CompanyCluster قابل بازبینی. یک اسکیمای PostgreSQL مشترک (`core`/`raw`/`ops`/`analytics`) + JSONB به‌جای schema-per-site (جایگزین‌ها ثبت شده؛ تصمیم با مدیر).
- `docs/ADR/ERD-001-multisource.md`: ERD (Mermaid)، دیکشنری ستون‌ها/قیدها، جریان داده، قواعد normalization (واحد مبنا تومان؛ دوره/نوع حقوق؛ تاریخ جلالی/بدون offset با `Asia/Tehran` + ثبت `assumed_tz`؛ Karboom JSON-LD با `strict=False` و `employmentType` کدگذاری‌شده)، dedup درون/بین‌منبعی (خوشه، هرگز حذف؛ fixture هرگز خوشه نمی‌شود)، ماشین حالت lifecycle (expired_only_with_evidence؛ خطای شبکه هرگز حذف نیست)، retention (raw/observation نامحدود فشرده؛ soft status؛ PII ممنوع)، mapping از `job_posts`/`scrape_runs` و طرح تست ۱۲ بخشی.
- تصمیم‌های باز مدیر: مدل مشترک vs schema-per-site؛ retention؛ تاریخ مرجع/ساعت؛ مجوز JobVision/Karboom/Quera؛ هدف PostgreSQL؛ PII؛ تأیید طرح تست.
- وضعیت runtime بدون تغییر: dev (`jobs-dev-dashboard`, `127.0.0.1:8051`, fixture) و production (`jobs-dashboard`/`jobs-scheduler`, `0.0.0.0:8050`) دست‌نخورده.

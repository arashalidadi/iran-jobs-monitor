# PROJECT MEMORY — iran-jobs-monitor
> **این فایل «حافظهٔ پروژه» است. هر مدل هوش مصنوعی (آنلاین یا روی سرور) قبل از هر کاری باید این فایل را بخواند تا کل کانتکست پروژه را به یاد بیاورد.**
> آخرین به‌روزرسانی: 2025-12-08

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

**قانون طلایی سرور:** روی سرور سرویس‌های دیگر (یک سایت و…) در حال اجراست. قبل از هر تغییری: پورت آزاد را چک کن، فقط داخل پوشهٔ پروژه کار کن، از `docker compose` استفاده کن (نه نصب سیستمی)، و هیچ سرویس موجودی را دست نزن.

## 3) معماری و تصمیم‌های کلیدی (چرا این‌طوری؟)

```
┌──────────────────────────────────────────────────────────────┐
│  Scheduler (APScheduler داخل کانتینر scheduler)              │
│  هر روز ساعت 6/12/18/22 (قابل تغییر در .env: SCRAPE_CRON_HOURS)│
│  └─► pipeline.run_site("jobvision")                          │
│        1. List API → ۳۰ آگهی آخر × صفحات                     │
│        2. آگهی‌های ناشناخته → Detail API → ذخیرهٔ کامل        │
│        3. بعد از ۱۵۰ آگهی پشت‌سرهمِ شناخته → توقف (KNOWN_STOP)│
│        4. آگهی‌های غایب از لیستِ دیده‌شده → is_active=False   │
│  └─► backfill (فقط بار اول): sitemap ~۵۶هزار شناسه →           │
│        برای هرکدام Detail API → ذخیرهٔ کامل (کند و پیوسته)    │
└──────────────┬───────────────────────────────────────────────┘
               ▼
   SQLite (WAL) در ./data/jobs.db   ← یک فایل، volume داکر
               ▲
┌──────────────┴───────────────────────────────────────────────┐
│  Dashboard (Dash + Plotly، کانتینر dashboard، پورت 8050)      │
│  هر رفرش مستقیم از DB می‌خواند ← آگهی جدید بلافاصله دیده می‌شود│
└──────────────────────────────────────────────────────────────┘
```

- **الگوی پلاگین:** هر سایت = یک کلاس `Scraper` در `app/scraper/<site>.py` + یک خط در `SCRAPERS` (رجیستری در `app/scraper/__init__.py`). افزودن سایت جدید چیزی جز این لازم ندارد.
- **استحکام در برابر تغییر API:** همهٔ فیلدها با توابع `find_by_keys()` و `g()` از `base.py` با نام‌های جایگزین استخراج می‌شوند + کل JSON خام در ستون `raw_json` ذخیره می‌شود تا هیچ داده‌ای از دست نرود.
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
│   ├── PLAN.md                # نقشهٔ راه فاز ۰ تا ۵ (تا ۱۰ سایت)
│   ├── DASHBOARD.md           # مستند کامل داشبورد (هر کارت و نمودار)
│   ├── DEPLOY.md              # راهنمای استقرار (systemd/docker/nginx/عیب‌یابی)
│   └── AGENT_RUNBOOK.md       # دستورالعمل عملیاتی مدل هوش مصنوعی
├── app/
│   ├── database.py            # engine + WAL + sessionmaker + init_db()
│   ├── models.py              # JobPost (۲۰+ ستون) + ScrapeRun (لاگ اجرا)
│   ├── pipeline.py            # run_site / run_backfill / mark_stale_inactive
│   ├── scheduler.py           # APScheduler + اجرای روزانه + coalesce
│   ├── scraper/
│   │   ├── base.py            # BaseScraper + g() + find_by_keys() + parse_salary/parse_date/html_to_text
│   │   ├── jobvision.py       # اسکرپر JobVision (List/Detail/sitemap)
│   │   └── __init__.py        # SCRAPERS = {"jobvision": JobVisionScraper, ...}
│   └── dashboard/app.py       # داشبورد Dash (RTL، دارک، وزیرمتن، Interval رفرش)
├── scripts/
│   ├── init_db.py             # ساخت جداول
│   ├── scrape_once.py         # اجرای دستی یک‌باره (--site --backfill --limit --no-details)
│   └── import_data.py         # ایمپورت CSV/XLSXهای تحلیل قدیمی
└── data/                      # jobs.db (حجم بالا → gitignore)
```

## 5) ستون‌های اصلی جدول `job_post`

`id, site, source_id (unique با site), url, title, company_name, company_logo_url, province, city, job_type, work_mode, experience_level, category, salary_min, salary_max, salary_text, skills (JSON), description (متن ساده‌شده), posted_at, deadline, is_active, first_seen_at, last_seen_at, raw_json`
+ جدول `scrape_runs`: لاگ هر اجرا (شروع/پایان/تعداد جدید/خطاها).

## 6) APIهای JobVision (تأییدشده با پروژه‌های واقعی گیت‌هاب)

- **لیست:** `POST https://candidateapi.jobvision.ir/api/v1/JobPost/List`
  payload: `{"pageSize":30,"requestedPage":1,"sortBy":0,"searchTimeRange":0,"keyword":"","searchId":null}` → `data.jobPosts[]`, `data.totalCount` (sortBy=0 = جدیدترین)
- **جزئیات:** `GET https://candidateapi.jobvision.ir/api/v1/JobPost/Detail?jobPostId={id}` (شرح HTML، مهارت‌ها، حقوق، دسته‌ها)
- **سایت‌مپ:** `GET https://jobvision.ir/sitemap/jobposts.xml` (~۵۶k شناسه برای backfill)
- Headers معمولی مرورگر لازم است؛ بین درخواست‌ها تأخیر `SCRAPE_DELAY_SECONDS` (پیش‌فرض ۱.۵s).

## 7) وضعیت فعلی و کارهای انجام‌شده

- [x] کد کامل فاز ۱ (فقط JobVision): اسکرپر + پایپ‌لاین + دیتابیس + داشبورد + اسچدولر + داکر + مستندات — همه در گیت‌هاب `main`
- [x] `PROJECT_MEMORY.md` (همین فایل) + `docs/AGENT_RUNBOOK.md` (دستورالعمل عملیاتی مدل)
- [ ] استقرار روی سرور `/home/duna/iran-jobs-monitor` با docker compose (پورت 8050)
- [ ] backfill کامل JobVision (تعداد نهایی را با `SELECT COUNT(*) FROM job_posts` ببین)
- [ ] تایید دسترس‌پذیری داشبورد روی `http://2.26.0.137:8050`

## 8) کارهای بعدی (Backlog به‌ترتیب)

1. **مانیتورینگ پایداری:** چک روزانهٔ `scrape_runs` برای خطاها؛ اگر خطای 429/403 دیدی `SCRAPE_DELAY_SECONDS` را بالا ببر.
2. **فاز ۲ — Jobinja:** API/سایت‌مپ را کشف کن، کلاس `JobinjaScraper` بساز، در `SCRAPERS` ثبت کن، تست `--site jobinja --limit 20`.
3. **فاز ۳ — IranTalent** (احتمالاً نیاز به هندل‌کردن صفحات HTML دارد).
4. **داشبورد:** صفحهٔ مقایسهٔ بین‌سایتی، نمودار مهارت‌های پرتقاضا (Top-N از skills)، فیلتر شهر/دسته.
5. **بکاپ:** cron روی سرور: `sqlite3 data/jobs.db ".backup data/backup-$(date +%F).db"` + نگه‌داشتن ۱۴ نسخه.
6. **اختیاری:** تبدیل به PostgreSQL وقتی مجموع آگهی‌ها > چند میلیون.

## 9) دستورهای روزمره (روی سرور)

```bash
cd /home/duna/iran-jobs-monitor
docker compose ps                    # وضعیت
docker compose logs -f scheduler     # لاگ جمع‌آوری
docker compose exec scheduler python -m scripts.scrape_once --site jobvision   # جمع‌آوری دستی
docker compose exec scheduler python -m scripts.scrape_once --site jobvision --limit 50   # تست کوچک
docker compose exec dashboard python -c "from app.database import SessionLocal; from app.models import JobPost; s=SessionLocal(); print(s.query(JobPost).count())"
docker compose down && docker compose up -d --build   # ری‌استارت/آپدیت بعد از pull
git pull origin main                  # بعد از هر پوش جدید از بیرون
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

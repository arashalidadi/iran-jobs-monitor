# ایران جاب مانیتور | Iran Jobs Monitor

پایش و تحلیل **لحظه‌ای** آگهی‌های شغلی سایت‌های ایرانی — شروع با **جاب‌ویژن (jobvision.ir)** و به‌تدریج تا ۱۰ سایت برتر.

هر اگهی به‌محض انتشار در سایت مبدأ شناسایی می‌شود، با **تمام جزئیات** (عنوان، شرکت، شهر، نوع همکاری، سطح تجربه، حقوق، مهارت‌ها، توضیحات کامل، تاریخ انتشار و ...) در دیتابیس ذخیره می‌شود و داشبورد تحلیلی همه شاخص‌ها را به‌صورت لحظه‌ای نمایش می‌دهد.

## قابلیت‌ها

- اسکرپر جاب‌ویژن با API داخلی سایت (بدون نیاز به مرورگر — سریع و پایدار)
- بک‌فیل کامل همه اگهی‌های فعلی از سایت‌مپ رسمی (`sitemap/jobposts.xml`)
- تشخیص خودکار اگهی جدید و افزودن در نزدیک‌ترین اجرا به دیتابیس (پیش‌فرض ۴ بار در روز، قابل تنظیم تا هر ساعت)
- دیتابیس SQLite (پیش‌فرض، بدون نصب اضافه) یا PostgreSQL — با SQLAlchemy
- داشبورد تحلیل لحظه‌ای: کارت‌های KPI + ۵ نمودار (Bar، Line، Pie، Donut، Scatter) + جدول آخرین اگهی‌ها
- رفرش خودکار داشبورد (پیش‌فرض هر ۵ دقیقه) — داده هر بار مستقیم از دیتابیس خوانده می‌شود
- غیرفعال‌سازی خودکار اگهی‌های منقضی
- ساختار پلاگینی برای افزودن سایت‌های جدید (Jobinja، ایران‌تالنت و ...)
- ذخیره JSON خام هر اگهی — هیچ داده‌ای از دست نمی‌رود و فیلدهای جدید قابل افزودن‌اند
- کاملاً رایگان: فقط ابزارهای متن‌باز

## معماری

```
iran-jobs-monitor/
├── app/
│   ├── scraper/
│   │   ├── base.py          # کلاس پایه اسکرپرها + ابزارهای استخراج
│   │   └── jobvision.py     # اسکرپر جاب‌ویژن (List API / Detail API / Sitemap)
│   ├── dashboard/
│   │   └── app.py           # داشبورد Dash (۵ نمودار + KPI + جدول)
│   ├── models.py            # مدل‌های دیتابیس (JobPost, ScrapeRun)
│   ├── database.py          # اتصال SQLAlchemy (SQLite WAL / PostgreSQL)
│   ├── pipeline.py          # پایپ‌لاین ذخیره + dedup + بک‌فیل
│   └── scheduler.py         # زمان‌بند APScheduler (۴ بار در روز)
├── scripts/
│   ├── init_db.py           # ساخت جداول
│   ├── scrape_once.py       # اجرای یک‌باره (بک‌فیل / روزانه)
│   └── import_data.py       # ورود داده‌های قبلی پروژه تحلیل (CSV/XLSX)
├── docs/
│   ├── PLAN.md              # نقشه راه فازها
│   ├── DASHBOARD.md         # مستندات کامل داشبورد
│   ├── DEPLOY.md            # راهنمای گام‌به‌گام نصب روی سرور
│   └── AGENT_RUNBOOK.md     # دستورالعمل عملیاتی مدل هوش مصنوعی
├── PROJECT_MEMORY.md        # حافظه پروژه (کانتکست کامل برای هر مدل/انسان)
├── config.py                # تنظیمات مرکزی (خواندن از .env)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## شروع سریع با Docker (توصیه‌شده روی سرور)

```bash
git clone https://github.com/arashalidadi/iran-jobs-monitor.git
cd iran-jobs-monitor
cp .env.example .env
docker compose up -d --build
# داشبورد: http://SERVER_IP:8050

# بک‌فیل تستی ۲۰۰ اگهی:
docker compose exec scheduler python -m scripts.scrape_once --site jobvision --backfill --limit 200

# بک‌فیل کامل (چند ساعت؛ خودکار ادامه می‌دهد):
docker compose exec -d scheduler python -m scripts.scrape_once --site jobvision --backfill
```

اجرای بدون داکر و استقرار systemd: راهنمای کامل در `docs/DEPLOY.md`.

## پیکربندی (.env)

| متغیر | پیش‌فرض | توضیح |
|---|---|---|
| `DATABASE_URL` | `sqlite:///data/jobs.db` | مسیر دیتابیس؛ برای PostgreSQL متناسب با آن |
| `ENABLED_SITES` | `jobvision` | سایت‌های پایش‌شده (جدا با کاما) |
| `SCRAPE_DELAY_SECONDS` | `1.5` | تاخیر محترمانه بین درخواست‌ها |
| `MAX_PAGES` | `0` | حداکثر صفحه در هر اجرا (0 = تا پایان) |
| `JOBVISION_KEYWORD` | خالی | فیلتر کلیدواژه (خالی = همه اگهی‌ها) |
| `KNOWN_STOP` | `150` | توقف افزایشی پس از دیدن این تعداد اگهی تکراری |
| `SCRAPE_CRON_HOURS` | `6,12,18,22` | ساعت‌های اجرای روزانه اسکرپ (`*` = هر ساعت) |
| `TIMEZONE` | `Asia/Tehran` | منطقه‌زمانی |
| `DASH_PORT` | `8050` | پورت داشبورد |
| `DASH_REFRESH_SECONDS` | `300` | فاصله رفرش خودکار داشبورد |

## مستندات

- [حافظه پروژه — اولین چیزی که باید خواند](PROJECT_MEMORY.md)
- [نقشه راه و فازها](docs/PLAN.md)
- [مستندات داشبورد تحلیلی](docs/DASHBOARD.md)
- [راهنمای دیپلوی روی سرور](docs/DEPLOY.md)
- [دستورالعمل مدل هوش مصنوعی](docs/AGENT_RUNBOOK.md)

## افزودن سایت جدید (مثلاً Jobinja)

۱. فایل `app/scraper/jobinja.py` بسازید و کلاسی با همین امضا تعریف کنید:

```python
from app.scraper.base import BaseScraper

class JobinjaScraper(BaseScraper):
    site_name = "jobinja"
    base_url = "https://jobinja.ir"

    def fetch_listings(self, page=1):
        ...  # -> (list[dict], has_more) با همان کلیدهای خروجی جاب‌ویژن

    def fetch_detail(self, source_id, url=None):
        ...  # -> dict جزئیات کامل
```

۲. در `app/scraper/__init__.py` به `SCRAPERS` اضافه کنید.
۳. در `.env` مقدار `ENABLED_SITES=jobvision,jobinja` بگذارید. همین!
پایپ‌لاین، دیتابیس، زمان‌بند و داشبورد بدون هیچ تغییری آن را هم پایش می‌کنند.

## ملاحظات اخلاقی و قانونی

این پروژه فقط برای مصرف شخصی، آموزشی و تحلیلی است. داده‌ها فقط از صفحات عمومی سایت‌ها خوانده می‌شود و با تاخیر محترمانه (`SCRAPE_DELAY_SECONDS`) بین درخواست‌ها، سر سایت مبدأ فشار اضافی نمی‌آید. مسئولیت استفاده تجاری با کاربر است.

## لایسنس

MIT

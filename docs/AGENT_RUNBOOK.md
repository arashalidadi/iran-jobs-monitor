# AGENT RUNBOOK — دستورالعمل عملیاتی مدل هوش مصنوعی
> هر بار که مدل (آنلاین یا روی سرور) شروع به کار کرد، این فایل را بخواند و طبق آن عمل کند.
> این مکمل `PROJECT_MEMORY.md` است: آن فایل «دانش» است، این فایل «چگونه عمل کنیم».

> **به‌روزرسانی Phase 2 (۲۰۲۶-۱۲-۲۱) — این بخش بر بخش‌های زیرین اولویت دارد:**
> - مسیر کاری agent در فازهای توسعه **`/home/duna/iran-jobs-monitor-dev`** است، روی شاخهٔ `arena/c7ff8990-iran-jobs-monitor`.
> - مسیر تولید `/home/duna/iran-jobs-monitor` **فقط‌خواندنی** است: هیچ نوشتن، stop/restart/build/pull، و هیچ دست‌زدن به کانتینرهای `jobs-dashboard`/`jobs-scheduler`، پورت 8050، `data/` یا `.env` آن مجاز نیست.
> - قاعدهٔ «cwd را روی /home/duna/iran-jobs-monitor بگذار» و checklist مبتنی بر `docker compose` در زیر، **فقط برای عملیات تولیدی با تأیید صریح مدیر** معتبر است؛ برای کار توسعهٔ داخلی روی checkout `-dev` اعمال نشود.
> - stack توسعه حالا یک Compose مستقل دارد: `docker-compose.dev.yml` (project `iran-jobs-monitor-dev`، کانتینر `jobs-dev-dashboard`، شبکه/volume جدا، `127.0.0.1:8051`، بدون scheduler). جزئیات و اثبات جداسازی در `../PHASE2_DEV_STACK_AUDIT_FA.md`.
> - دستورهای dev: `docker compose -f docker-compose.dev.yml up -d` / `down` (هرگز `docker compose` بدون `-f` در مسیر dev اجرا نشود). DB توسعه fixture است (`scripts/seed_dev_fixture.py`, `site="fixture"`). **تا روشن‌شدن مجوز JobVision/Karboom/Quera، هیچ ingest/crawler در dev اجرا نمی‌شود.**
> - تاریخچه (قبل از مجوز): stack توسعه اجرا نشده بود — `../PHASE2_ISOLATION_AUDIT_FA.md` همچنان سند ممیزی اولیه است.
> - تحلیل منابع در `docs/SITES/` انجام شد؛ شمارهٔ ۱ اولویت JobVision است ولی **پیش‌شرط ادامه، تصمیم مدیر دربارهٔ Terms و robots مسیر Detail** است.

> **به‌روزرسانی Phase 3-طرح (۲۰۲۶-۱۲-۲۲ UTC، ساعت سیستم؛ ADR-000) — معماری پیشنهادی، بدون پیاده‌سازی:**
> - اختلاف زمان: ساعت سیستم/NTP روی ۲۰۲۶-۱۲-۲۲ UTC هم‌گام است، ولی تاریخ مرجع اسناد ۱۴ دسامبر ۲۰۲۶ است؛ ساعت تغییر داده نشد و شواهد زندهٔ `docs/SITES/*` با بنر `PROVISIONAL` علامت‌گذاری شدند (`docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`).
> - پیشنهاد معماری چندمنبعی: `docs/ADR/ADR-001-multisource-data-model.md` (وضعیت Proposed) + `docs/ADR/ERD-001-multisource.md` (ERD، دیکشنری، نرمال‌سازی واحدها، dedup، lifecycle، retention، طرح تست).
> - **هیچ کد/schema/crawler/migration/تغییر DB یا production در این فاز انجام نمی‌شود** تا مدیر ADR-001، سیاست retention و مجوز منابع را تأیید کند. تغییر schema فقط در DB آزمایشی dev و پس از تأیید مجاز است.
> - زیرساخت فعلی dev (`jobs-dev-dashboard` روی `127.0.0.1:8051`، DB fixture) همان است؛ production (`jobs-dashboard`/`jobs-scheduler`، `0.0.0.0:8050`) دست‌نخورده.

---

## CHECKLIST شروع هر نشست

```text
1. cwd را روی /home/duna/iran-jobs-monitor بگذار.
2. سلامت سریع:
   docker compose ps                     # هر دو سرویس Up باشند
   curl -s -o /dev/null -w '%{http_code}' http://localhost:8050/   # باید 200 باشد
3. وضعیت داده:
   docker compose exec dashboard python -c "from app.database import SessionLocal; from app.models import JobPost, ScrapeRun; s=SessionLocal(); print('jobs:', s.query(JobPost).count())"
4. لاگ آخرین اجرای اسچدولر: docker compose logs --tail 50 scheduler
5. اگر همه‌چیز سالم است → ادامهٔ بک‌لاگ (PROJECT_MEMORY §8). اگر نه → عیب‌یابی (پایین).
```

## عیب‌یابی سریع

| علامت | اولین اقدام | دومین اقدام |
|---|---|---|
| dashboard نیست (curl ≠ 200) | `docker compose ps` → اگر Exited: `docker compose up -d dashboard` | `docker compose logs dashboard` |
| scheduler خطای HTTP در لاگ | معمولاً 429/403 → `SCRAPE_DELAY_SECONDS=3` در `.env` و `docker compose restart scheduler` | هدرها را چک کن (`scraper/base.py`) |
| تعداد آگهی بالا نمی‌رود | `scrape_runs.error_message` را بخوان | List API را با curl دستی تست کن (پایین) |
| DB locked | چک کن دو کانتینر هم‌زمان بنویسند (فقط scheduler می‌نویسد) | WAL فعال است (`database.py`) |

## تست دستی API JobVision (وقتی مشکوک به بلاک شدن)

```bash
curl -sS -X POST https://candidateapi.jobvision.ir/api/v1/JobPost/List \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)' \
  --data '{"pageSize":3,"requestedPage":1,"sortBy":0}' | head -c 800
```
اگر JSON با `data.jobPosts` برگشت → شبکه/پراکسی مشکل ندارد، مشکل کد است. اگر 403/429 → delay را بالا ببر یا User-Agent را عوض کن.

## قوانین سخت (هرگز نقض نکن)

1. **خارج از `/home/duna/iran-jobs-monitor` هیچ فایلی نساز یا تغییر نده.**
2. پورت‌های دیگر سرور را نپرس/تغییر نده؛ فقط 8050 برای این پروژه.
3. `docker compose down` فقط داخل پوشهٔ پروژه و برای سرویس‌های همین compose.
4. پسورد سرور/SSH را در هیچ فایلی ننویس؛ در چت یا متغیرهای موقت نگه دار.
5. قبل از `git pull`/merge در صورت تغییر اسکیمای دیتابیس، از `data/jobs.db` بکاپ بگیر.
6. هر تغییر مهم در کد → commit با پیام واضح + به‌روزرسانی `PROJECT_MEMORY.md` §7 و §8.

## افزودن سایت کاریابی جدید (روال استاندارد ۶ مرحله‌ای)

```text
1. API/سایت‌مپ سایت را با curl کشف کن (نمونهٔ jobvision.py را الگو بگیر).
2. app/scraper/<site>.py بساز: کلاس از BaseScraper ارث‌بری، متدهای fetch_listings/fetch_detail را پیاده کن.
3. فیلدها را با find_by_keys()/g() استخراج کن (تا ساختار API عوض شود نمی‌شکند) و raw_json را هم بده.
4. یک خط در app/scraper/__init__.py → SCRAPERS اضافه کن.
5. تست: docker compose exec scheduler python -m scripts.scrape_once --site <site> --limit 20
6. SCRAPE_CRON_HOURS را نگاه کن؛ در PROJECT_MEMORY.md §8 وضعیت را آپدیت کن.
```

## تفسیر داده‌ها (برای تحلیل)

- `first_seen_at` = زمان ورود به دیتابیس ما (برای رشد/روند استفاده کن).
- `posted_at` = ادعای خود سایت (ممکن است ناقص باشد؛ nullable).
- `salary_min/max` = ریال یا تومان بسته به سایت — همیشه `salary_text` را کنارش ببین؛ واحد در raw_json هست.
- `is_active=0` یعنی آگهی از لیست عمومی سایت حذف شده (تاریخ حذف ≈ آخرین `last_seen_at`).

## گزارش هفتگی که مدل باید تولید کند (پیشنهادی)

- تعداد آگهی جدید در ۷ روز به تفکیک سایت (SQL روی first_seen_at)
- Top ۱۰ شرکت/شهر/دستهٔ جدید
- سلامت اسکرپرها (تعداد خطا در scrape_runs)
- رشد ذخیره‌سازی: `du -sh data/jobs.db`

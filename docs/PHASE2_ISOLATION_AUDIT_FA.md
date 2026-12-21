# ممیزی جداسازی محیط توسعه (Phase 2 — گام ۰)

> **به‌روزرسانی ۲۰۲۶-۱۲-۲۱ (پس از مجوز مدیر):** مدیر ساخت یک Compose مستقل توسعه را تأیید کرد. `docker-compose.dev.yml` ساخته شد و داشبورد توسعه در `127.0.0.1:8051` اجرا شد. مستند جداسازی/اجرا: `docs/PHASE2_DEV_STACK_AUDIT_FA.md`. بخش زیر تاریخچهٔ ممیزی اولیه (قبل از مجوز) است و `docker-compose.yml` اصلی همچنان دست‌نخورده مانده است.

**تاریخ اجرا:** ۲۰۲۶-۱۲-۲۱ (UTC)
**مرجع سیاست:** `docs/AGENT_PHASE2_SERVER_POLICY_FA.md`
**نتیجه یک‌خطی:** production هیچ تغییری نخورد؛ checkout توسعه سالم و روی شاخهٔ درست است؛ اما **stack توسعه اجرا نشد** چون Compose فعلی از نظر نام کانتینر و پورت با production برخورد دارد.

---

## ۱. audit فقط‌خواندنی production

| مورد | مقدار مشاهده‌شده |
|---|---|
| مسیر production | `/home/duna/iran-jobs-monitor` |
| شاخه | `main` |
| commit | `cb01243ddc3bb0b1e9fdd11c7d4994a4e38b9ea3` |
| working tree | تمیز (`git status --short --branch` → `## main...origin/main`) |
| Compose project | `iran-jobs-monitor` → `/home/duna/iran-jobs-monitor/docker-compose.yml` |
| کانتینر وب | `jobs-dashboard` — Up 10 days (healthy) — `0.0.0.0:8050->8050/tcp` |
| کانتینر زمان‌بند | `jobs-scheduler` — Up 10 days — `8050/tcp` |
| سرویس عمومی | `http://2.26.0.137:8050/` |

فرمان‌های به‌کاررفته فقط‌خواندنی بودند: `ls`, `git branch/rev-parse/status`, `docker ps --format`, `docker compose ls`.
هیچ `docker compose up/down/restart/build`, هیچ `git pull/checkout/reset` و هیچ نوشتن فایل در مسیر production انجام نشد.
هیچ فایل `.env` یا secret چاپ نشد. پورت‌های ۸۰/۴۴۳، nginx، firewall و mailcow/ERP دست‌نخورده ماندند.

## ۲. checkout توسعه

| مورد | مقدار |
|---|---|
| مسیر | `/home/duna/iran-jobs-monitor-dev` |
| شاخه | `arena/c7ff8990-iran-jobs-monitor` |
| commit | `0263b95 docs: define isolated internal dev stack policy` |
| وضعیت | تمیز، بدون فایل تغییر‌یافته |
| مبنای مقایسه | commit production `cb01243` (نیازمند ancestor بودن تأیید شد) |
| تفاوت با main | ۲ commit جلوتر، فقط مستندات: `3af98c1`, `0263b95` — ۱۵ فایل در `docs/`، ۸۳۶ خط افزوده، صفر تغییر در کد اجرایی |
| remote | `origin = https://github.com/arashalidadi/iran-jobs-monitor.git`؛ در این clone ref `origin/main` یا `main` محلی وجود نداشت، بنابراین مقایسه با commit مبنا (که همان HEAD خط production است) انجام شد |

هیچ merge/rebase/switch/push انجام نشد. شاخه تغییر نکرد.

## ۳. audit فایل Compose موجود در checkout توسعه

`docker-compose.yml` در مسیر dev عیناً همان فایل production است و **برای اجرای هم‌زمان امن نیست**:

| # | مورد | ریسک | شدت |
|---|---|---|---|
| ۱ | `container_name: jobs-dashboard` و `container_name: jobs-scheduler` | نام کانتینرها با کانتینرهای زندهٔ production یکسان است. `docker compose up` در dev یا با خطای name-conflict شکست می‌خورد، یا در صورت توقف موقت production نام‌ها را تصاحب می‌کند — و ابزارهای بعدی ممکن است کانتینر اشتباه را هدف بگیرند | مسدودکننده |
| ۲ | `ports: "8050:8050"` | روی همهٔ interfaceها (۰.۰.۰.۰) bind می‌کند و با پورت زندهٔ production تصادم دارد؛ سیاست فقط `127.0.0.1:8051` را مجاز کرده | مسدودکننده |
| ۳ | سرویس `scheduler` با `command: python -m app.scheduler` | اجرای crawler/زمان‌بند در dev ممنوع است (خطر جمع‌آوری تکراری و نوشتن داده) | مسدودکننده |
| ۴ | `env_file: .env` و volume `./data:/app/data` | فایل `.env` و پوشهٔ `data/` در checkout dev وجود ندارند؛ اجرا آن‌ها را می‌سازد و در حالت پیش‌فرض `sqlite:///data/jobs.db` نسبی است — جداسازی داده صریحاً اعلام نشده و می‌تواند با مسیر تولید اشتباه شود | زیاد |
| ۵ | نبود `name:` برای پروژه | نام پروژه از نام پوشه (`iran-jobs-monitor-dev`) مشتق می‌شود که متمایز است، اما با وجود بندهای ۱ و ۲ این تمایز بی‌اثر است | متوسط |
| ۶ | `DASH_HOST` پیش‌فرض `0.0.0.0` در `config.py`/`.env.example` | حتی با تغییر mapping پورت، خود برنامه روی همهٔ interfaceها گوش می‌دهد | متوسط |

### تصمیم
طبق سیاست («اگر جداسازی کامل معلوم نیست، چیزی را اجرا نکن و گزارش بده»):
- **هیچ کانتینر، image، volume یا شبکه‌ای در مسیر dev ساخته یا اجرا نشد.**
- هیچ پورت جدیدی باز نشد و firewall تغییر نکرد.
- `docker-compose.yml` عوض نشد (تغییر فایل Docker در این مرحله در دامنهٔ مجاز نبود).
- Phase 2 برای تحلیل منابع به stack اجرایی نیاز ندارد؛ کل کار این فاز مستندسازی است.

## ۴. پیشنهاد تغییر امن (نیازمند تأیید مدیر، اجرا نشده)

اگر مدیر بخواهد داشبورد dev فقط برای مشاهدهٔ داخلی اجرا شود:

1. یک فایل جدا `docker-compose.dev.yml` (بدون دست‌زدن به فایل فعلی) با:
   - `name: iran-jobs-monitor-dev` (project name صریح)
   - سرویس فقط `dashboard`، بدون `scheduler`
   - `container_name: jobs-dashboard-dev`
   - `ports: ["127.0.0.1:8051:8050"]`
   - `DASH_HOST=127.0.0.1` در `.env.dev`
   - `DATABASE_URL=sqlite:///data-dev/jobs.dev.db` + volume `./data-dev:/app/data-dev`
2. `.env.dev` خارج از گیت (gitignore) با دادهٔ آزمایشی/خالی؛ هیچ اشاره‌ای به DB یا فایل production.
3. قبل از هر اجرا: `docker compose -p iran-jobs-monitor-dev -f docker-compose.dev.yml config` برای تأیید نهایی نام‌ها/پورت/volume.
4. اجرای crawler/زمان‌بند در dev فقط با DB آزمایشی جدا و تأیید صریح بعدی مدیر.

## ۵. تأیید نهایی وضعیت
- Production changed: **NO**
- Production services restarted: **NO**
- Dev stack started: **NO** (به دلیل تصادم‌های بالا)
- Firewall/ports opened: **NO**

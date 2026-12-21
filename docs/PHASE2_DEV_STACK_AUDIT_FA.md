# ممیزی stack توسعه — تأیید جداسازی و اجرای داشبورد روی 127.0.0.1:8051

**تاریخ:** ۲۰۲۶-۱۲-۲۱ UTC | **checkout:** `/home/duna/iran-jobs-monitor-dev` | **شاخه:** `arena/c7ff8990-iran-jobs-monitor`
**فایل compose:** `docker-compose.dev.yml` (فقط توسعه) | **وضعیت نهایی:** `jobs-dev-dashboard` healthy، bind روی `127.0.0.1:8051`

## ۱) هم‌ترازیِ جداسازی (dev در برابر production)

| بُعد | production | stack توسعه | جداست؟ |
|---|---|---|---|
| مسیر checkout | `/home/duna/iran-jobs-monitor` (`main`) | `/home/duna/iran-jobs-monitor-dev` (`arena/c7ff8990-iran-jobs-monitor`) | ✅ |
| Compose project | `iran-jobs-monitor` | `iran-jobs-monitor-dev` (`name:` صریح) | ✅ |
| کانتینر(ها) | `jobs-dashboard`, `jobs-scheduler` | فقط `jobs-dev-dashboard` (هیچ scheduler/crawler ندارد) | ✅ |
| Image | `iran-jobs-monitor-dashboard` (`sha256:58f8a793…`) | `iran-jobs-monitor-dev-dashboard:local` (`sha256:f70a71d9…`) | ✅ image جدا، prod بازسازی نشد |
| Network | `iran-jobs-monitor_default` | `iran-jobs-monitor-dev-network` | ✅ |
| داده | bind: `/home/duna/iran-jobs-monitor/data → /app/data` | named volume: `iran-jobs-monitor-dev-data → /app/data-dev` | ✅ هیچ مسیر/volume مشترکی نیست |
| `DATABASE_URL` | (از `.env` تولیدی) | `sqlite:////app/data-dev/jobs-dev.db` (اسکریپت seed با گارد `DEV_STACK=1` و پیشوند مسیر رد می‌کند) | ✅ |
| `.env` | دارد و خوانده می‌شود | **هیچ `.env` در checkout dev وجود ندارد** و compose هیچ `env_file` ندارد؛ همهٔ متغیرها inline هستند | ✅ |
| Bind/Port | `0.0.0.0:8050` (+`[::]:8050`) | فقط `127.0.0.1:8051` | ✅ firewall باز نشد |
| سرویس‌های فعال | dashboard + scheduler | فقط dashboard | ✅ scheduler/crawler خاموش |
| `ENABLED_SITES` | مقدار تولیدی | `""` (خالی) + `SCRAPE_DELAY_SECONDS=3` | ✅ سطح crawler بسته است |

## ۲) خروجی زندهٔ ممیزی (بعد از اجرا)

```
docker inspect jobs-dev-dashboard:
  Project=iran-jobs-monitor-dev | Container=/jobs-dev-dashboard
  Network=iran-jobs-monitor-dev-network
  Mounts=volume:iran-jobs-monitor-dev-data->/app/data-dev
  DATABASE_URL=sqlite:////app/data-dev/jobs-dev.db
  DASH_HOST=0.0.0.0  DASH_PORT=8051  ENABLED_SITES=  DEV_STACK=1

ss -tlnp:
  LISTEN 127.0.0.1:8051   (فقط loopback)
  LISTEN 0.0.0.0:8050     (production، بدون تغییر)

docker ps:
  jobs-dev-dashboard | iran-jobs-monitor-dev-dashboard:local | Up 8 minutes (healthy) | 8050/tcp, 127.0.0.1:8051->8051/tcp
  jobs-dashboard     | iran-jobs-monitor-dashboard           | Up 10 days (healthy)      | 0.0.0.0:8050->8050/tcp, [::]:8050->8050/tcp
  jobs-scheduler     | iran-jobs-monitor-scheduler           | Up 10 days                | 8050/tcp

curl http://127.0.0.1:8050/ → 200   (production)
curl http://127.0.0.1:8051/ → 200   (dev)
```

## ۳) دادهٔ آزمایشی (بدون DB تولیدی)
داشبورد بدون جدول/دادهٔ موجود در DB نمی‌تواند کوئری بزند (طرح واکشی مستقیم از DB است)، پس طبق مجوز، DB آزمایشیِ **خالی ولی با اسکیما** به‌علاوهٔ fixture ساختگی ساخته شد:
- `scripts/seed_dev_fixture.py` — تنها با `DEV_STACK=1` و `DATABASE_URL` با پیشوند `sqlite:////app/data-dev/` اجرا می‌شود؛ ۲۴ رکورد **تقلبی** با `site="fixture"`، عنوان‌های حاوی کلمهٔ `(fixture)`، شرح «متن ساختگی… هیچ دادهٔ واقعی نیست»، `raw_json={"fixture":true}` و یک `ScrapeRun` با وضعیت `success`.
- اجرا در کانتینر یک‌بارمصرف بدون انتشار پورت: `docker compose -f docker-compose.dev.yml run --rm --no-deps dashboard python -m scripts.seed_dev_fixture` → «seeded fixture rows: 24».
- هیچ داده/فایل/volume ای از production خوانده یا mount نشد.

## ۴) اثبات کارکرد (رندر واقعی در مرورگر)
صفحهٔ `http://127.0.0.1:8051/` در مرورگر باز شد و محتوا رندر کرد: KPIها (۲۴ آگهی، ۴ شرکت)، «۱۰ شهر با بیشترین اگهی»، «توزیع سطح تجربه»، «روند ۳۰ روز اخیر»، «توزیع نوع همکاری»، «شرکت‌ها: تعداد اگهی در برابر میانگین حقوق» و جدول «آخرین اگهی‌های شناسایی‌شده» با ردیف‌های fixture.
نکته: `POST /_dash-update-component` دستی با payload قدیمی Dash 2 خطای ۵۰۰ داد؛ Dash نسخهٔ ۴.۵.۲ (همان نسخهٔ prod) قالب payload متفاوتی می‌خواهد — با مرورگر واقعی مشکلی نبود. (نسخه‌های dev و prod یکسان‌اند: dash 4.5.2, flask 3.1.3, plotly 7.2.0, pandas 3.1.2)

## ۵) چیزهایی که انجام **نشد**
- هیچ جمع‌آوری زنده از سایت‌ها (JobVision/Karboom/Quera و …)، هیچ crawler/ingest، هیچ scheduler.
- هیچ migration یا تغییر اسکیما در کد اپ؛ هیچ تغییری در production، کانتینرها، volume، DB یا `.env` آن.
- هیچ پورت firewall باز نشد؛ پورت جدیدی به‌جز `127.0.0.1:8051` bind نشد.
- هیچ commit برای دادهٔ fixture یا DB انجام نشد (data-dev در `.gitignore` است؛ DB در named volume است).

## ۶) بازتولید
```bash
cd /home/duna/iran-jobs-monitor-dev
docker compose -f docker-compose.dev.yml build
docker compose -f docker-compose.dev.yml run --rm --no-deps dashboard python -m scripts.seed_dev_fixture
docker compose -f docker-compose.dev.yml up -d
docker compose -f docker-compose.dev.yml down      # توقف dev (به prod کاری ندارد)
```

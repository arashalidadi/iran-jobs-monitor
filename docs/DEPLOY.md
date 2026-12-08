# راهنمای گام‌به‌گام دیپلوی روی سرور (Ubuntu)

> مسیر پیش‌فرض این پروژه روی سرور: `/home/duna/iran-jobs-monitor` — کاربر: `duna`

## ۱) پیش‌نیازها

```bash
sudo apt update
sudo apt install -y git
sudo apt install -y docker.io docker-compose-plugin   # یا docker-ce طبق مستند رسمی داکر
sudo usermod -aG docker duna && newgrp docker        # اجرای داکر بدون sudo
```

## ۲) دریافت پروژه از GitHub

```bash
cd /home/duna
git clone https://github.com/arashalidadi/iran-jobs-monitor.git
cd iran-jobs-monitor
```

## ۳) پیکربندی

```bash
cp .env.example .env
nano .env
```

مقادیر مهم: `SCRAPE_DELAY_SECONDS` (تاخیر بین درخواست‌ها)، `SCRAPE_CRON_HOURS` (ساعت‌های اجرای روزانه)، `DASH_PORT`.

**قبل از اجرا، تداخل پورت را چک کنید** (سرور مشترک است):

```bash
ss -tlnp | grep 8050    # اگر خروجی داد، در .env مقدار DASH_PORT را عوض کنید و در compose هم پورت را متناسب کنید
```

## ۴) اجرای دائمی با Docker (توصیه‌شده)

```bash
docker compose up -d --build
docker compose ps          # هر دو سرویس باید Up باشند
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8050/    # باید 200 باشد
```

سرویس‌ها با `restart: unless-stopped` بعد از ری‌بوت سرور خودشان بالا می‌آیند.
منابع هر کانتینر محدود شده (dashboard حداکثر 1GB RAM، scheduler حداکثر 512MB) تا با سرویس‌های دیگر سرور تداخل نکند.

## ۵) بک‌فیل اولیه — مهم‌ترین قدم

اول تست کوچک، بعد کامل:

```bash
# تست روی ۲۰۰ اگهی
docker compose exec scheduler python -m scripts.scrape_once --site jobvision --backfill --limit 200

# بک‌فیل کامل همه اگهی‌های فعلی جاب‌ویژن با جزئیات کامل (چند ساعت؛ در پس‌زمینه)
docker compose exec -d scheduler python -m scripts.scrape_once --site jobvision --backfill

# پیشرفت زنده:
docker compose logs -f scheduler
```

نکات:
- بک‌فیل کامل به‌ازای هر اگهی حدود ۱.۵ ثانیه تاخیر محترمانه دارد؛ پس برای ~۵۰ هزار اگهی چند ساعت طول می‌کشد و بی‌دردسر در پس‌زمینه ادامه می‌یابد.
- اگر می‌خواهید سریع فقط فهرست اگهی‌ها را بگیرید و جزئیات را بعداً کامل کنیم: `--no-details` به دستور اضافه کنید.

## ۶) تست داشبورد

```bash
# داخل سرور:
curl -s http://localhost:8050/ | head -c 500
# از بیرون (بعد از باز کردن پورت): http://SERVER_IP:8050
```

## ۷) اجرای بدون داکر (جایگزین: venv + systemd)

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -m scripts.init_db
python -m scripts.scrape_once --site jobvision --backfill --limit 200
python -m app.dashboard.app
```

فایل `/etc/systemd/system/jobs-dashboard.service`:

```ini
[Unit]
Description=Iran Jobs Monitor - Dashboard
After=network.target

[Service]
User=duna
WorkingDirectory=/home/duna/iran-jobs-monitor
ExecStart=/home/duna/iran-jobs-monitor/.venv/bin/python -m app.dashboard.app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

فایل `/etc/systemd/system/jobs-scheduler.service`:

```ini
[Unit]
Description=Iran Jobs Monitor - Scheduler
After=network.target

[Service]
User=duna
WorkingDirectory=/home/duna/iran-jobs-monitor
ExecStart=/home/duna/iran-jobs-monitor/.venv/bin/python -m app.scheduler
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now jobs-dashboard
sudo systemctl enable --now jobs-scheduler
systemctl status jobs-dashboard jobs-scheduler
journalctl -u jobs-scheduler -f
```

## ۸) فایروال و nginx (اختیاری)

```bash
# ساده: باز کردن پورت
sudo ufw allow 8050/tcp
```

یا با nginx روی دامنه:

```nginx
server {
    listen 80;
    server_name jobs.example.com;
    location / {
        proxy_pass http://127.0.0.1:8050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## ۹) بکاپ دیتابیس

```bash
cron روزانه (مثال ساعت ۳ بامداد):
0 3 * * * cd /home/duna/iran-jobs-monitor && sqlite3 data/jobs.db ".backup data/backup-$(date +\%F).db" && ls data/backup-*.db | head -n -14 | xargs -r rm
```

## عیب‌یابی

| مشکل | راه‌حل |
|---|---|
| خطای 403/429 در لاگ اسکرپر | `SCRAPE_DELAY_SECONDS` را به ۳ یا بیشتر افزایش دهید و `docker compose restart scheduler` |
| داشبورد خالی است | `docker compose exec scheduler python -m scripts.scrape_once --site jobvision` را یک‌بار اجرا کنید |
| «پاسخ خالی از Detail API» | طبیعی است؛ اگهی منقضی‌شده است یا حذف شده — رکورد با عنوان «؟» می‌ماند و در اجراهای بعدی با داده درست پر می‌شود |
| تغییر ساختار API جاب‌ویژن | JSON خام در ستون `raw_json` ذخیره شده؛ اسکرپر را بر اساس آن به‌روز کنید |
| پورت 8050 اشغال است | در `.env` مقدار `DASH_PORT` را تغییر دهید و پورت mapping در `docker-compose.yml` را هم متناسب کنید |
| لاگ‌ها | `docker compose logs -f scheduler` یا `journalctl -u jobs-scheduler -f` (حالت systemd) |

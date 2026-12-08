"""زمان‌بند اجرای دوره‌ای اسکرپ — با APScheduler.

به‌محض انتشار اگهی جدید در سایت مبدأ، در نزدیک‌ترین اجرای زمان‌بندی‌شده
(پیش‌فرض ساعت‌های ۶، ۱۲، ۱۸ و ۲۲) شناسایی و در دیتابیس ذخیره می‌شود.
برای تشخیص «در لحظه‌تر» مقدار SCRAPE_CRON_HOURS را روی * بگذارید (هر ساعت).
"""
import logging
import time

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from app.pipeline import run_site
from config import ENABLED_SITES, SCRAPE_CRON_HOURS, TIMEZONE

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
log = logging.getLogger("scheduler")


def scrape_all():
    log.info("اجرای زمان‌بندی‌شده برای: %s", ENABLED_SITES)
    for site in ENABLED_SITES:
        try:
            run_site(site)
        except Exception:
            log.exception("اجرای سایت %s خطا داد", site)
        time.sleep(5)


def main():
    sched = BlockingScheduler(timezone=TIMEZONE)
    hours = SCRAPE_CRON_HOURS.strip()
    trigger = CronTrigger(hour="*" if hours in ("*", "") else hours, minute=2, timezone=TIMEZONE)
    sched.add_job(scrape_all, trigger, id="scrape_all", max_instances=1, coalesce=True)
    log.info("زمان‌بند روشن شد (ساعت‌های اجرا=%s | منطقه‌زمانی=%s)", hours, TIMEZONE)
    try:
        sched.start()
    except (KeyboardInterrupt, SystemExit):
        log.info("زمان‌بند متوقف شد")


if __name__ == "__main__":
    main()

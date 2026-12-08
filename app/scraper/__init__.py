"""رجیستری اسکرپرها — افزودن سایت جدید فقط یک کلاس و یک خط است."""
from app.scraper.base import BaseScraper
from app.scraper.jobvision import JobVisionScraper

SCRAPERS = {
    "jobvision": JobVisionScraper,
    # فاز بعدی (docs/PLAN.md):
    # "jobinja": JobinjaScraper,
    # "irantalent": IranTalentScraper,
}


def get_scraper(name: str):
    try:
        return SCRAPERS[name]
    except KeyError as exc:
        raise KeyError(f"اسکرپر '{name}' تعریف نشده است. سایت‌های موجود: {sorted(SCRAPERS)}") from exc

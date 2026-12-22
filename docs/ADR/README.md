# دفتر تصمیم‌های معماری (ADR)

| شناسه | عنوان | وضعیت | تاریخ (ساعت سیستم) |
|---|---|---|---|
| [ADR-000](ADR-000-time-baseline-and-provisional-evidence.md) | مبنای زمانی و provisional بودن شواهد زنده | Accepted (قاعدهٔ موقت) | 2026-12-22 |
| [ADR-001](ADR-001-multisource-data-model.md) | معماری دادهٔ چندمنبعی (Source/Raw/Observation/Job/Company) | **Proposed** — منتظر تأیید مدیر | 2026-12-22 |
| [ERD-001](ERD-001-multisource.md) | نمودار و فرهنگ موجودیت‌ها، نرمال‌سازی، dedup، lifecycle، retention، طرح تست | همراه ADR-001 | 2026-12-22 |

قواعد این پوشه:
- هر ADR یک تصمیم است، نه سند طراحی کامل؛ جزئیات به فایل ERD/ضمیمه لینک می‌شود.
- وضعیت‌ها: `Proposed` → `Accepted` → `Superseded`/`Rejected`. هیچ ADR-ای بدون تأیید مدیر `Accepted` نمی‌شود به‌جز قواعد عملیاتی ثبت اختلاف (ADR-000).
- پیاده‌سازی schema/کد فقط پس از Accepted شدن و فقط در محیط dev انجام می‌شود؛ production دست‌نخورده می‌ماند.
- در این فاز (Phase 3-طرح) **هیچ** crawler، adapter، ingest، migration یا تغییر DB (حتی dev) انجام نمی‌شود.

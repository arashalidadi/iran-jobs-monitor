# ADR-001 — معماری دادهٔ چندمنبعی: Source / Raw / Observation / Job / Company

**وضعیت:** Proposed (پیشنهاد قابل‌بازبینی — هیچ پیاده‌سازی/تغییر schema انجام نشده) | **تاریخ:** ۲۰۲۶-۱۲-22 UTC (ساعت سیستم؛ نگاه کنید به ADR-000)
**مراجع:** `docs/PROJECT_GOALS.md` §۱-۲/۱-۳ (نسخه ۲.۱ + متمم ۱۴ دسامبر)، `docs/ARCHITECTURE_AUDIT_PROPOSAL_FA.md`، `docs/SITES/*.md`، `app/models.py` (وضعیت فعلی).
**ضمیمهٔ تفصیلی:** [ERD-001](ERD-001-multisource.md) — نمودار Mermaid، دیکشنری موجودیت‌ها/ستون‌ها، قواعد نرمال‌سازی واحدها، الگوریتم dedup، ماشین حالت lifecycle، سیاست retention و طرح تست.

---

## ۱. زمینه و محدودیت‌ها

- مدل فعلی فقط دو جدول دارد: `job_posts` (با `UniqueConstraint(site, source_id)` و یک ستون `raw_json`) و `scrape_runs` [REPO].
- تحلیل ده منبع (`docs/SITES/README.md`) نشان داد منابع از نظر ساختار ناهمگون‌اند: JobVision API غنی با `salary{min,max}` (واحد میلیون تومان طبق `[REPO]`)، Karboom/Quera/IranTalent با `JobPosting` JSON-LD (واحد حقوق غایب یا متنی، `employmentType` در Karboom رشتهٔ JSON کدگذاری‌شده با HTML entities و `json.loads(strict=False)`)، و منابع HTML-محور [OBSERVED، provisional طبق ADR-000].
- قواعد ثابت پروژه: «هیچ‌چیز گم نشود» (raw در JSONB)، تاریخچهٔ تغییرات نگه داشته شود، تحلیل سراسری بین‌سایتی ممکن باشد، migration نسخه‌دار و بدون اتلاف، و هر تصمیم بزرگ نیازمند تأیید مدیر است [REPO: PROJECT_GOALS].
- در این فاز **ممنوعیت‌ها**: هیچ crawler/adapter/ingest/migration/تغییر schema (حتی dev) تا تأیید مدیر؛ JobVision/Karboom/Quera تا روشن‌شدن مجوز غیرفعال [دستور مدیر].
- دادهٔ fixture-dev (`site="fixture"`) هرگز نباید با دادهٔ واقعی اشتباه شود [دستور مدیر].

## ۲. تصمیم پیشنهادی (خلاصه)

1. **چهار لایهٔ صریح:** `Source` (ثبت منبع و سیاست) → `RawPayload` (پاسخ خام تغییرناپذیر، آدرس‌پذیر با sha256) → `Observation` (یک مشاهدهٔ زمان‌دار از یک رکورد منبع + خروجی پارس‌شده و provenance) → `Job`/`Company` (هستهٔ نرمال‌شده و قابل‌پرس‌وجو). تاریخچه و رویدادها در `JobSnapshot`/`JobLifecycleEvent` و خوشه‌های بین‌منبعی در `JobCluster`/`CompanyCluster` نگه داشته می‌شوند.
2. **یک اسکیمای مشترک PostgreSQL** (`core`, `raw`, `ops`, `analytics`) به‌جای schema-per-site؛ تفاوت‌ها با `source_id`, `external_id`, `parser_version` و `JSONB` منبع‌ویژه در `Observation.parsed_jsonb`/`SourceRecord.extra` و raw payload مدیریت می‌شوند. (جایگزین‌ها در §۴.)
3. **raw هرگز mutate نمی‌شود:** هر بار مشاهدهٔ موفق، payload در `RawPayload` (فشرده، محتوامحور) ثبت و `Observation` به آن لینک می‌شود. شناسه‌ها و payload تکراری dedupe می‌شوند (یک body = یک ردیف raw).
4. **Normalization «نمایش» است نه جایگزین منبع:** هر مقدار نرمال‌شده قابل ردیابی به `observation_id` + `parser_version` + مسیر فیلد خام است؛ مقدار ناشناخته `NULL`/`unknown` می‌ماند.
5. **Dedup محافظه‌کارانه و قابل بازبینی:** یکتایی درون‌منبعی روی `(source_id, external_id)`؛ خوشه‌سازی بین‌منبعی فقط با blocking + امتیاز و «لینک/خوشه»، هرگز حذف یا overwrite رکورد منبع. ادغام خودکار پایین‌اطمینان ممنوع.
6. **Lifecycle جدا از وضعیت crawl:** وضعیت آگهی و رویدادهایش مستقل از موفقیت/شکست اجرای خزنده است؛ خطای شبکه هرگز «حذف» نیست.
7. **تفکیک fixture از real در سطح داده:** `data_origin` (`live`/`fixture`/`legacy_sqlite`/`manual`) روی `Observation`/`Job` و فیلتر پیش‌فرض `data_origin='live'` در نماهای تحلیلی؛ `source` نوع `fixture` جدا و هرگز وارد خوشه‌های بین‌منبعی نمی‌شود.
8. **PostgreSQL هدف نهایی** با migration نسخه‌دار (Alembic)؛ SQLite فعلی production دست‌نخورده آرشیو می‌شود؛ مهاجرت dry-run با تطبیق شمارش/hash پیش از cutover.

## ۳. مدل موجودیت‌ها (خلاصه — جزئیات در ERD-001)

| موجودیت | نقش | کلیدها/نکات |
|---|---|---|
| `Source` | ثبت منبع (jobvision, karboom, quera, fixture, legacy_sqlite …) | `code` یکتا، `kind` (api/jsonld/html/legacy/fixture)، `policy_status` (`blocked`/`conditional`/`approved`)، `enabled` پیش‌فرض false، `robots_url`، `terms_url`، `rate_policy_json` |
| `CrawlRun` | یک اجرای خزنده/پردازش | `id`, `source_id`, `started_at`, `finished_at`, `status`, شمارنده‌ها، `error_summary_json` (توسعه‌یافته‌تر از `ScrapeRun` فعلی) |
| `RawPayload` | پاسخ خام تغییرناپذیر | `id`, `sha256` یکتا، `content_type`, `encoding`, `body_compressed` (bytea/object ref), `byte_size`, `first_seen_at` |
| `SourceRecord` | هویت رکورد در منبع | یکتا `(source_id, external_id)`؛ `entity_type` (job/company)، `canonical_url`، `identity_method` (`external_id`/`url_hash`/`synthetic`)، `first_seen_at`, `last_seen_at` |
| `Observation` | یک مشاهدهٔ زمان‌دار از SourceRecord | `source_record_id`, `crawl_run_id`, `raw_payload_id`, `observed_at` (UTC), `http_status`, `parser_version`, `parsed_jsonb`, `content_hash`, `data_origin`, `is_meaningful_change` |
| `Job` | هویت نرمال‌شدهٔ آگهی (یک ردیف به‌ازای هر SourceRecord واقعی، بدون ادغام فیزیکی) | `source_record_id` یکتا، فیلدهای مشترک، `data_origin`, `status`, `first_seen_at`, `last_seen_at`, `source_published_at`, `last_changed_at`, `closed_at` |
| `JobSnapshot` | نسخه‌های تغییر‌یافتهٔ آگهی | `job_id`, `observation_id`, `snapshot_hash`, `snapshot_jsonb`, `captured_at`؛ فقط روی تغییر معنادار یا بازبینی دوره‌ای |
| `JobLifecycleEvent` | رویدادهای وضعیت | `job_id`, `event` (`discovered`, `updated`, `expired_from_source`, `http_gone`, `missing_from_listing`, `reactivated`, `removed_confirmed`, `unknown_again`), `evidence_json`, `occurred_at` |
| `JobFieldProvenance` | ردیابی مبدأ هر فیلد کلیدی (اختیاری/برای تناقض‌ها) | `job_id`, `field`, `observation_id`, `raw_path`, `parser_version`, `value_hash` |
| `Company` / `CompanyRecord` | شرکت نرمال‌شده + نگاشت به منبع | `name_normalized`, `website`, `domain`, `logo_url`, `source` link جدا (`CompanySourceRecord`) |
| `Location`, `Skill`, `Category`, `Benefit` | ابعاد مشترک با alias | `name_fa`, `name_en`, `slug`, جدول alias — نگاشت از مقادیر خام |
| `JobSkill`, `JobCategory`, `JobBenefit`, `JobLocation` | روابط چندبه‌چند | `source_value` خام + `normalized_id` |
| `JobCluster` / `JobClusterMember` / `CompanyCluster` | خوشه‌سازی بین‌منبعی قابل بازبینی | `confidence`, `rule`, `reviewed_by`, `review_status`؛ عضویت هرگز جای رکورد منبع را نمی‌گیرد |
| `SourceObservationStaging` (اختیاری/موقت) | محل نگهداری payload خام قبل از پارس؛ فقط ops | قابل پاک‌سازی طبق retention |

`SalaryObservation` یا فیلدهای حقوق در `Job` + `JobSnapshot`: `salary_min`, `salary_max`, `salary_currency` (`IRT` تومان — واحد مبنا)، `salary_period` (`monthly`/`yearly`/`daily`/`hourly`/`unknown`), `salary_type` (`exact`/`range`/`from`/`to`/`negotiable`/`unknown`), `salary_is_estimated` (اگر منبع تخمینی اعلام کرده)، `salary_raw_text`, `salary_raw_unit` و `salary_source_note` (مثلاً «میلیون تومان، دورهٔ ماهانه — طبق REPO»).

## ۴. جایگزین‌ها و چرایی رد

| جایگزین | چرا پیشنهاد نمی‌شود |
|---|---|
| **schema-per-site** در یک PostgreSQL (پیشنهاد قبلی مدیر در PROJECT_GOALS) | تکثیر جدول/منطق، شکستن پرس‌وجوهای بین‌منبعی، هزینهٔ migration و تست چندبرابر. همان اهداف (استقلال فیلدهای منبع‌ویژه، «قاعدهٔ طلایی نام‌گذاری») با `source_id` + `JSONB` + `raw_payload` + یک لایهٔ `analytics` قابل حصول‌اند. اگر مدیر اصرار کند، می‌توان لایهٔ `analytics` را همان مدل مشترک نگه داشت و `core` را per-source کرد — اما هزینهٔ نگهداری بالاتر است. **تصمیم نهایی با مدیر.** |
| دیتابیس جدا به‌ازای هر منبع | تحلیل سراسری، dedup و داشبورد یکپارچه را غیرعملی می‌کند. |
| فقط همان `job_posts` فعلی + ستون‌های بیشتر | تاریخچه/پرووننس/شرکت/مهارت مستقل/رویداد lifecycle را ندارد؛ raw فقط یک JSON آخرین وضعیت است. |
| ذخیرهٔ raw فقط روی دیسک/object store بدون ردیف DB | ردیابی، retention و لینک‌دهی سخت‌تر؛ پیشنهاد: ردیف متادیتا در DB + بدنهٔ فشردهٔ محتوامحور (bytea یا فایل آدرس‌پذیر). |
| ادغام فیزیکی رکوردهای تکراری بین‌سایتی | برگشت‌ناپذیر، منبع‌کش و خطاپذیر؛ خوشهٔ قابل‌بازبینی جایگزین است. |

## ۵. پیامدها و قواعد اجرایی

- **هیچ تغییر production**: schema جدید فقط در محیط dev و پس از تأیید مدیر در `docs/ADR/ADR-001` اعمال می‌شود؛ `job_posts`/`scrape_runs` فعلی تا migration آرشیو می‌مانند.
- **پارسر نسخه‌دار:** هر adapter/parser دارای `parser_version` و fixture تست است؛ تغییر parser = نسخهٔ جدید، بدون mutate خروجی‌های قبلی.
- **Scheduler:** فعال‌سازی `Source.enabled=true` فقط با `policy_status='approved'` و تصمیم مکتوب مدیر؛ در dev هیچ منبع واقعی فعال نیست.
- **fixture:** `data_origin='fixture'` و `Source.kind='fixture'`؛ هر خروجی تحلیلی پیش‌فرض fixture را حذف می‌کند؛ تست‌ها علاوه بر fixture‌های skeleton از payload مصنوعی تولیدی استفاده می‌کنند.
- **زمان:** همهٔ `*_at`ها UTC؛ هشدار ADR-000 دربارهٔ اختلاف ساعت روی برچسب‌گذاری داده‌ها اعمال می‌شود (بدون بازنویسی زمان).
- **محدودیت‌های حقوقی:** JobVision conditional با دو مانع Terms و robots مسیر Detail؛ Karboom/Quera سیاست داده `[UNKNOWN]`؛ IranTalent Terms غیرتجاری — تا تصمیم مدیر هیچ‌کدام ingest نمی‌شوند و در DB ساخته شدن رکورد `Source` با `enabled=false` هم منوط به تأیید است (در این فاز فقط سند).

## ۶. پرسش‌های باز (نیازمند تصمیم مدیر پیش از پیاده‌سازی)

1. تأیید مدل مشترک + JSONB (`ADR-001`) در برابر schema-per-site.
2. تأیید سیاست retention پیشنهادی: نگهداری نامحدود raw (فشرده) و snapshot‌ها؛ حذف/کاهش حجم فقط پس از تصمیم بعدی. آیا سقف حجم/بازهٔ نگهداری می‌خواهید؟
3. تاریخ مرجع رسمی/رفع اختلاف ساعت (ADR-000).
4. مجوز دادهٔ JobVision/Karboom/Quera (شرط ورود `Source.enabled=true`).
5. هدف PostgreSQL (Supabase موجود یا PostgreSQL محلی/سرور) و اینکه migration rehearsal کجا انجام شود.
6. سیاست PII: تأیید اینکه فقط دادهٔ عمومیِ سازمانی/آگهی ذخیره می‌شود و اطلاعات تماس شخصی در scope نیست.
7. تأیید طرح تست (§۷ ERD-001) به‌عنوان Definition of Done فاز بعد.

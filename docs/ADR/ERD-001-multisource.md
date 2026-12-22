# ERD-001 — طراحی تفصیلی دادهٔ چندمنبعی (ضمیمهٔ ADR-001)

**وضعیت:** Proposed — سند طراحی، بدون پیاده‌سازی | **تاریخ:** ۲۰۲۶-۱۲-۲۲ UTC (ساعت سیستم؛ ADR-000)
هرجا برچسب نیامده، محتوا `[INFERRED]` از اسناد/کد موجود است. هیچ endpoint یا فیلد سایت تازه‌ای در این سند کشف/تأیید نمی‌شود.

## ۰. اصول طراحی
- raw تغییرناپذیر است؛ هر مشاهده یک ردیف `Observation` با `observed_at` UTC و `parser_version` می‌گیرد.
- هیچ حذف فیزیکی رکورد/بودجه‌بندی raw در فاز اول؛ حذف فقط با tombstone و رویداد audit.
- یکتایی هویت درون‌منبعی قطعی است؛ ادغام بین‌منبعی خوشهٔ قابل بازبینی است، نه حذف.
- فیلد ناشناخته `NULL` می‌ماند؛ حدس ممنوع. هر مقدار نرمال‌شده به raw/provenance لینک دارد.
- fixture و live در داده و نماها جدا هستند.

## ۱. ERD (Mermaid)

```mermaid
erDiagram
    SOURCE ||--o{ SOURCE_RECORD : "owns"
    SOURCE ||--o{ CRAWL_RUN : "runs"
    SOURCE ||--o{ RAW_PAYLOAD : "fetches"
    SOURCE ||--o{ POLICY_NOTE : "has"
    CRAWL_RUN ||--o{ OBSERVATION : "produces"
    RAW_PAYLOAD ||--o{ OBSERVATION : "backed_by"
    SOURCE_RECORD ||--o{ OBSERVATION : "observed_as"
    SOURCE_RECORD ||--o| JOB : "normalizes_to"
    SOURCE_RECORD ||--o| COMPANY_RECORD : "normalizes_to"
    JOB ||--o{ JOB_SNAPSHOT : "has_versions"
    OBSERVATION ||--o{ JOB_SNAPSHOT : "captured_in"
    JOB ||--o{ JOB_LIFECYCLE_EVENT : "has_events"
    JOB ||--o{ JOB_FIELD_PROVENANCE : "field_origin"
    OBSERVATION ||--o{ JOB_FIELD_PROVENANCE : "supports"
    JOB ||--o{ JOB_SKILL : "requires"
    SKILL ||--o{ JOB_SKILL : "used_in"
    JOB ||--o{ JOB_CATEGORY : "classified_as"
    CATEGORY ||--o{ JOB_CATEGORY : "classifies"
    JOB ||--o{ JOB_LOCATION : "located_in"
    LOCATION ||--o{ JOB_LOCATION : "location_of"
    JOB ||--o{ JOB_BENEFIT : "offers"
    BENEFIT ||--o{ JOB_BENEFIT : "offered_in"
    COMPANY ||--o{ COMPANY_RECORD : "has_source_record"
    COMPANY ||--o{ JOB : "employer_of"
    COMPANY ||--o{ COMPANY_CLUSTER_MEMBER : "may_belong_to"
    COMPANY_CLUSTER ||--o{ COMPANY_CLUSTER_MEMBER : "groups"
    JOB ||--o{ JOB_CLUSTER_MEMBER : "may_belong_to"
    JOB_CLUSTER ||--o{ JOB_CLUSTER_MEMBER : "groups"
    LOCATION ||--o{ LOCATION_ALIAS : "aliases"
    SKILL ||--o{ SKILL_ALIAS : "aliases"
    CATEGORY ||--o{ CATEGORY_ALIAS : "aliases"
    BENEFIT ||--o{ BENEFIT_ALIAS : "aliases"
    SOURCE ||--o{ COMPANY_RECORD : "lists"
```

> یادداشت Mermaid: این ERD روی Mermaid 10+ ترسیم شده است؛ اگر رندر GitHub از این تعداد رابطه پشتیبانی نکند، در فاز پیاده‌سازی `docs/ADR/ERD-001.svg` تولید می‌شود. نام جدول‌ها در دیکشنری §۲ مرجع‌اند.

## ۲. دیکشنری موجودیت‌ها (PostgreSQL)

انواع: `uuid` برای PKها (یا `bigint generated always as identity` برای جداول پرحجم `raw_payload`/`observation`)، همهٔ زمان‌ها `timestamptz` UTC.

### `source`
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | uuid | PK |
| code | text | UNIQUE؛ `jobvision`, `karboom`, `quera`, `irantalent`, `fixture`, `legacy_sqlite` |
| name_fa | text | نام نمایشی |
| base_url | text | دامنهٔ canonical |
| kind | text | CHECK (`api`, `jsonld`, `html`, `legacy`, `fixture`) |
| policy_status | text | CHECK (`blocked`, `conditional`, `approved`, `unknown`)؛ پیش‌فرض `unknown` |
| policy_ref | text | لینک به `docs/SITES/<code>.md` / بند تصمیم مدیر |
| robots_url, terms_url | text | نگهداری نشانی سند حقوقی؛ متن کامل در `PolicyNote` snapshot |
| rate_policy_json | jsonb | سقف نرخ/تأخیر تأییدشده؛ خالی = غیرفعال |
| enabled | boolean | DEFAULT false؛ فقط با `policy_status='approved'` و تأیید مدیر true می‌شود |
| created_at, updated_at | timestamptz | |

### `crawl_run`
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | uuid | PK |
| source_id | uuid | FK → source |
| mode | text | (`listing`, `detail`, `sitemap`, `manual`, `seed_fixture`) |
| started_at, finished_at | timestamptz | UTC |
| status | text | (`running`, `success`, `partial`, `failed`, `aborted_policy`) |
| pages_fetched, records_seen, records_new, records_updated, records_unchanged, records_failed | int | شمارنده‌ها |
| error_summary_json | jsonb | خطاها با دسته (network/http/parse/policy) |
| parser_version | text | نسخهٔ پارسر در این اجرا |

### `raw_payload` (تغییرناپذیر)
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | bigint | PK |
| source_id | uuid | FK؛ منبعی که اولین بار این payload را دیده |
| sha256 | bytea | UNIQUE سراسری (محتوامحور)؛ هر بدنه فقط یک ردیف |
| content_type | text | `application/json`, `text/html; charset=utf-8`, … |
| http_status | int | nullable |
| byte_size | int | اندازهٔ خام؛ `compressed_size` |
| body_gzip | bytea | بدنهٔ فشرده (یا `object_ref` در صورت انتقال به object store) |
| first_seen_at, last_seen_at | timestamptz | mutate فقط `last_seen_at`/`fetch_count` |
| fetch_count | int | تعداد دفعات دیده‌شدن همان body |
| tombstoned_at | timestamptz | nullable؛ حذف قانونی فقط بعد از سیاست retention |

### `source_record`
هویت یک رکورد در یک منبع (آگهی یا شرکت). برای آگهی fixture هم `source='fixture'` و `data_origin='fixture'`.
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | uuid | PK |
| source_id | uuid | FK |
| entity_type | text | (`job`, `company`) |
| external_id | text | شناسهٔ منبع؛ برای fixture مقدار synthetic با پیشوند `fix-` |
| identity_method | text | (`external_id`, `canonical_url`, `synthetic`, `legacy_row_id`) |
| canonical_url | text | بدون query ردیابی؛ UNIQUE جزئی؟ |
| data_origin | text | CHECK (`live`, `fixture`, `legacy_sqlite`, `manual`) |
| first_seen_at, last_seen_at | timestamptz | |
| last_seen_run_id | uuid | FK → crawl_run |
| — | — | UNIQUE `(source_id, entity_type, external_id)`؛ و برای `canonical_url` یک ایندکس یکتا جزئی در صورت وجود |

### `observation`
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | bigint | PK |
| source_record_id | uuid | FK |
| crawl_run_id | uuid | FK |
| raw_payload_id | bigint | FK؛ nullable اگر parse از منبع دیگر |
| observed_at | timestamptz | زمان ساعت سیستم (ADR-000: UTC ثبت می‌شود، provisional) |
| http_status | int | |
| parser_version | text | |
| parsed_jsonb | jsonb | خروجی پارسر (ساختار منبع‌ویژه + کلیدهای نرمال‌شده) |
| extracted_hash | bytea | sha256 از برون‌داد پارسرِ نرمال‌شده برای تشخیص تغییر |
| data_origin | text | از SourceRecord به ارث/تکرار برای فیلتر ارزان |
| is_meaningful_change | boolean | در برابر observation قبلی همان SourceRecord |
| error_json | jsonb | اگر parse ناقص بود |

ایندکس: `(source_record_id, observed_at DESC)`، `(extracted_hash)`.

### `job`
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | uuid | PK |
| source_record_id | uuid | FK UNIQUE → source_record (یکتا به‌ازای هر رکورد منبع واقعی؛ بدون ادغام فیزیکی) |
| company_id | uuid | FK → company، nullable |
| title | text | عنوان خام با حداقل نرمال‌سازی فاصله/کاراکتر |
| title_normalized | text | برای dedup/جست‌وجو |
| description_text | text | متن ساده (HTML strip) |
| description_html | text | در صورت وجود |
| employment_type | text[] | نرمال‌شده (`full_time`, `part_time`, `contract`, `internship`, `freelance`, `unknown`) + خام در `raw_attrs` |
| work_mode | text | (`onsite`, `remote`, `hybrid`, `unknown`) |
| experience_level | text | (`intern`, `junior`, `mid`, `senior`, `lead`, `unknown`) |
| experience_years_min, experience_years_max | numeric | nullable |
| education_level | text | nullable/unknown |
| province_id, city_id | uuid | FK → location، nullable |
| salary_min, salary_max | numeric(14,0) | واحد مبنا: **تومان (IRT)**؛ nullable |
| salary_currency | text | DEFAULT `IRT` (ثابت واحد مبنا؛ واحد اصلی در `salary_raw_unit`) |
| salary_period | text | (`monthly`, `yearly`, `daily`, `hourly`, `unknown`) |
| salary_type | text | (`exact`, `range`, `from`, `to`, `negotiable`, `unknown`) |
| salary_is_estimated | boolean | nullable |
| salary_raw_text | text | متن اصلی حقوق |
| salary_raw_unit | text | واحد اصلی (مثلاً `million_toman_per_month`) |
| source_category_raw | text | دستهٔ خام |
| source_location_raw | text | شهر/استان خام |
| source_attributes | jsonb | هر چیزی که در ستون مشترک جا نمی‌شود (مزایا، تحصیلات، سابقه، …) |
| url | text | |
| source_published_at | timestamptz | nullable، اگر منبع زمان اعلام کرده |
| source_expires_at | timestamptz | nullable، از منبع (مثل `validThrough` کاربوم) |
| status | text | CHECK (`active`, `stale_candidate`, `expired`, `removed`, `unknown`) |
| status_reason | text | آخرین دلیل معتبر + `evidence_event_id` |
| data_origin | text | CHECK (`live`, `fixture`, `legacy_sqlite`, `manual`) |
| first_seen_at, last_seen_at | timestamptz | |
| last_changed_at | timestamptz | |
| closed_at | timestamptz | nullable |
| last_observation_id | bigint | FK → observation |
| parser_version | text | آخرین پارسر |
| created_at, updated_at | timestamptz | |

ایندکس‌ها: `(status)`, `(company_id, status)`, `(city_id, status)`, `(source_published_at DESC)`, `(last_seen_at)`, GIN روی `source_attributes`, Unique `(source_record_id)`.

### `job_snapshot`
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | bigint | PK |
| job_id | uuid | FK |
| observation_id | bigint | FK |
| captured_at | timestamptz | |
| snapshot_hash | bytea | UNIQUE `(job_id, snapshot_hash)`؛ جلوگیری از تکرار |
| snapshot_jsonb | jsonb | فقط فیلدهای نرمال‌شدهٔ معنادار + `salary_raw_text` |
| change_reason | text | (`first_seen`, `meaningful_change`, `periodic_refresh`, `status_change`, `manual_review`) |

### `job_lifecycle_event`
| ستون | نوع | قید/یادداشت |
|---|---|---|
| id | bigint | PK |
| job_id | uuid | FK |
| event | text | CHECK (`discovered`, `updated`, `expired_from_source`, `http_gone`, `missing_from_listing`, `stale_candidate`, `reactivated`, `removed_confirmed`, `unknown_again`, `manual_status`) |
| occurred_at | timestamptz | |
| observation_id | bigint | nullable FK |
| crawl_run_id | uuid | nullable FK |
| evidence_json | jsonb | شمارش‌ها/کد HTTP/چند اجرای غایب |
| note | text | |

### `job_field_provenance` (فیلدهای کلیدی)
`job_id`, `field` (مثلاً `title`, `salary_min`, `city_id`), `observation_id`, `raw_path` (JSONPath/مسیر فیلد در payload خام یا DOM selector), `parser_version`, `value_hash`, `captured_at`. PK `(job_id, field)` برای آخرین مقدار + تاریخچه در snapshot‌ها. در فاز اول برای فیلدهای پرمناقشه (`salary_*`, `company_id`, `city_id`, `employment_type`) اجباری است.

### ابعاد مشترک
- `company`: `id`, `name_fa`, `name_normalized`, `website`, `domain`, `logo_url`, `industry`, `data_origin`, `created_at`, `updated_at`.
- `company_record`: نگاشت منبع→شرکت: `company_id`, `source_id`, `external_id`, `source_name_raw`, `source_url`, `data_origin` (UNIQUE `(source_id, external_id)`).
- `location`: `id`, `country='IR'`, `province`, `city`, `slug`, `parent_id` (self FK)، `normalized_name`؛ `location_alias`: `location_id`, `source_id` nullable, `alias`, `language`.
- `skill`: `id`, `name_fa`, `name_en`, `slug`؛ `skill_alias`.
- `category`: `id`, `name_fa`, `name_en`, `slug`, `parent_id`؛ `category_alias`.
- `benefit`: `id`, `name_fa`, `slug`؛ `benefit_alias`.
- جداول پیوند `job_skill`, `job_category`, `job_location`, `job_benefit` با ستون‌های `job_id`, `*_id`, `source_value_raw` (مقدار خام منبع), `confidence` (برای نگاشت‌های خودکار).

### `job_cluster` / `job_cluster_member` (dedup بین‌منبعی)
| ستون | نوع | یادداشت |
|---|---|---|
| cluster.id | uuid | PK |
| cluster.cluster_key | text | کلید مسدودساز پایدار |
| cluster.created_at, updated_at | | |
| member.job_id | uuid | FK UNIQUE (هر Job حداکثر در یک خوشهٔ «همان آگهی») |
| member.cluster_id | uuid | |
| member.method | text | (`exact_url`, `company_title_city_window`, `manual`, `title_city_window`) |
| member.confidence | numeric(4,3) | 0..1 |
| member.review_status | text | (`auto_high`, `needs_review`, `confirmed`, `rejected`) |
| member.evidence_json | jsonb | فیلدهای مقایسه‌شده/امتیازها |

`company_cluster_member` به همان شکل برای شرکت‌ها. هیچ‌کدام رکورد منبع را حذف/ادغام فیزیکی نمی‌کنند.

### `policy_note` (سند حقوقی زمان‌دار)
`id`, `source_id`, `kind` (`robots`/`terms`/`data_policy`/`manager_decision`), `url`, `retrieved_at`, `raw_payload_id`, `summary`, `label` (`OBSERVED`/`UNKNOWN`). تصمیم مدیر با `kind='manager_decision'` و `decided_by`, `decision` ثبت می‌شود؛ ورود به `Source.enabled` فقط با ارجاع به این رکورد.

## ۳. جریان داده

```
fetch → RawPayload (sha256, gzip) → parse(parser_version) → Observation(parsed_jsonb, hash)
      → normalize (unit/taxonomy mapping) → Job (+job_field_provenance)
      → diff vs previous snapshot → JobSnapshot (+ JobLifecycleEvent)
      → dedup clustering (بعد از نرمال‌سازی) → JobCluster/CompanyCluster
      → analytics views (پیش‌فرض: data_origin='live' AND status='active')
```

- **Idempotency:** fetch دوبارهٔ همان body فقط `raw_payload.last_seen_at/fetch_count` و `observation` با `is_meaningful_change=false` می‌سازد (یا طبق سیاست snapshot، observation تکراری ثبت می‌شود ولی snapshot جدید نه) — تصمیم دقیق: Observation برای هر بازدید ثبت می‌شود (تاریخچهٔ مشاهده)، اما `JobSnapshot` فقط روی تغییر معنادار/بازهٔ دوره‌ای.
- **parse شکست‌خورده:** observation با `error_json` ثبت می‌شود؛ Job قبلی تغییر نمی‌کند؛ شکست parser هرگز «حذف» به حساب نمی‌آید.

## ۴. normalization فیلدها و واحدها

| حوزه | قاعده | جزئیات/مثال | مبنای `[REPO/OBSERVED]` |
|---|---|---|---|
| کاراکتر/رقم | نرمال‌سازی NFKC + یکسان‌سازی ی/ک عربی/فارسی، ارقام فارسی/عربی → لاتین برای اعداد | `۱۲` → `12`؛ نیم‌فاصله حفظ/یکسان | parser پایه `to_float`/`parse_salary`/`parse_date` فعلی |
| حقوق — واحد مبنا | **تومان (IRT) به‌صورت عدد صحیح**؛ مقدار خام و واحد خام جداگانه ذخیره شود | JobVision: `salary{min,max}` در میلیون تومان → `salary_min = min * 1_000_000`, `salary_raw_unit='million_IRT_per_month'` (نیازمند تأیید با fixture و دیرتر با مجوز) | `[REPO]`/`[OBSERVED]` `docs/SITES/jobvision.md` |
| حقوق — انواع | `exact`/`range`/`from`/`to`/`negotiable`/`unknown`؛ فقط یک سر موجود = `from`/`to` | «از ۵۰ میلیون» → `from`, min=50M؛ «مبنا» → `negotiable` | `[OBSERVED]` فیلد متنی منابع |
| حقوق — دوره | `monthly` پیش‌فرض فقط اگر منبع تصریح کرده باشد؛ وگرنه `unknown` | «ساعتی» → `hourly`؛ سالانه → `yearly` | قاعدهٔ «حدس نزن» |
| ارز | واحد مبنا تومان؛ اگر ریال بود با `÷10` و ثبت `salary_raw_unit='IRR'` (نگه‌داشتن متن خام) | تبدیل فقط با شاهد صریح واحد در payload | `[INFERRED]` |
| تاریخ‌ها | UTC timestamptz؛ تاریخ جلالی → میلادی در parser با `parser_version`؛ ساعت بدون offset منبع: به‌عنوان زمان محلی ایران (`Asia/Tehran`, +03:30) تفسیر **و** در `parsed_jsonb` با `assumed_tz` ثبت شود؛ در صورت امکان بهتر: `source_tz_assumed` در `job_field_provenance` | Karboom: `YYYY-MM-DD HH:MM:SS` بدون offset + `validThrough` با `am/pm` → parser اختصاصی؛ JobVision ISO/SQL-like | `[OBSERVED]` karboom.md؛ `[REPO]` parse_date |
| اشتغال | `employmentType` → enum مشترک؛ Karboom مقدار رشتهٔ JSON کدگذاری‌شده با HTML entities (`cooperation_type: FULL_TIME`) → unescape + `json.loads`؛ نامعلوم → `unknown` | JobVision `jobType` … | `[OBSERVED]` karboom.md |
| مکان | Province/City از مقادیر خام با جدول alias؛ اگر فقط شهر بود و استان قابل استنتاج قطعی نبود، فقط `city_id` و `province_id=NULL` (بدون حدس) | «تهران» شهر و استان همنام | `[OBSERVED]` |
| شرکت | `company_name_raw` → `company_record`؛ نرمال‌سازی نام فقط برای match/dedup؛ نمایش نام خام | `(نام‌های تجاری متفاوت)` | `[INFERRED]` |
| مهارت/دسته/مزایا | جدول alias + `source_value_raw`؛ نگاشت حدسی بدون `confidence` و `needs_review` ممنوع | | `[INFERRED]` |
| URL | canonicalize: حذف `utm_*`/query ردیابی، lowercase host، حذف اسلش انتهایی | | `[REPO]` JobVision url |
| `mark_stale_inactive` فعلی (۴۵ روز) | در مدل جدید جای خود را به ماشین حالت §۶ می‌دهد؛ ۴۵ روز فقط «fallback» پس از چند اجرای موفق غایب است، نه یک قاعدهٔ کور | `[REPO]` `app/pipeline.py` |

## ۵. Deduplication

### ۵-۱. درون‌منبع
- کلید هویت: `(source_id, entity_type, external_id)`. اگر منبع `external_id` صریح ندارد (JobVision طبق `docs/SITES/jobvision.md`: `id` عددی؛ Karboom کد ۶ کاراکتری؛ … [OBSERVED/provisional]) → `identity_method='canonical_url'` با `sha256(canonical_url)` به‌عنوان `external_id` پیشونددار.
- fixture: `external_id = "fix-" + sha1(url|title|company)[:12]`؛ `data_origin='fixture'`؛ هرگز در خوشهٔ بین‌منبعی شرکت نمی‌کند.
- دو رکورد منبع نباید در `job` ادغام شوند؛ اگر یک منبع همان آگهی را دوباره با id جدید منتشر کرد، خوشهٔ درون‌منبعی (`same_source_repost`) با `needs_review` ثبت می‌شود.

### ۵-۲. بین‌منبعی (فقط خوشه، هرگز حذف)
1. **Blocking:** کلید = `(company_id یا company_name_normalized، city_id، بازهٔ ۷ روزهٔ source_published_at یا first_seen_at)`؛ اگر company نامشخص، از `(title_normalized, city_id, ±۷ روز)`.
2. **Score (پیشنهادی، قابل تنظیم):** شباهت عنوان (توکن/نرمال‌شده) ۰.۴ + شرکت (نام/دامنه) ۰.۳ + شهر ۰.۱ + فاصلهٔ زمانی ≤۳ روز ۰.۱ + هم‌پوشانی مهارت‌ها ۰.۱. آستانه‌ها: `≥0.85` → `auto_high` (هنوز فقط خوشه)؛ `0.60–0.85` → `needs_review`؛ `<0.60` → خوشه ساخته نمی‌شود.
3. **خروجی:** `JobCluster` حداکثر یک عضو از هر منبع (در صورت نیاز عضو تکراری درون یک منبع = `same_source_repost` جدا). گزارش `needs_review` برای بازبینی انسانی.
4. **Company:** یکتایی قطعی با `(source_id, external_id)`؛ خوشه‌سازی شرکت با دامنهٔ وب (مطمئن) یا نام نرمال + شهر (نیازمند بازبینی).

## ۶. Lifecycle آگهی (ماشین حالت)

```mermaid
stateDiagram-v2
    [*] --> active: discovered
    active --> active: updated (تغییر معنادار)
    active --> stale_candidate: missing_from_listing / parse_fail_threshold
    stale_candidate --> active: reactivated (دیده شد)
    stale_candidate --> expired: expired_from_source (validThrough گذشته) / missing N اجرا
    active --> expired: expired_from_source
    active --> removed: http_gone (404/410 در detail) یا removed_confirmed
    expired --> active: reactivated (تازه‌سازی از منبع)
    removed --> active: reactivated (منبع دوباره منتشر کرد)
    active --> unknown: multi_source_conflict_or_policy
    unknown --> active: resolved
```

قواعد شاهد:
- `expired_from_source` فقط با `source_expires_at < now` یا فیلد صریح انقضا (کاربوم `validThrough` [OBSERVED/provisional])؛
- `http_gone` فقط با 404/410 روی canonical URL (نه 403/429/5xx/timeout و نه CAPTCHA)؛
- `missing_from_listing` پس از ≥۳ اجرای موفق متوالی که رکورد در listing/sitemap دیده نشود، حداقل با فاصلهٔ ۲۴ ساعت → ابتدا `stale_candidate`، سپس `expired` (یا `removed` اگر شاهد حذف باشد)؛
- خطای شبکه/پارسر/سیاست هرگز وضعیت را تغییر نمی‌دهد (`unknown_again` صریح با شاهد)؛
- هر تغییر وضعیت یک `JobLifecycleEvent` می‌سازد؛ `status_reason` باید به `evidence_json` ارجاع دهد؛
- `closed_at` اولین زمان ورود به `expired`/`removed`؛ بازگشت به `active` آن را پاک نمی‌کند بلکه `reactivated` ثبت می‌شود (تاریخچه).
- fixture lifecycle جدا: فقط از `data_origin='fixture'` و در تست‌های شبیه‌سازی؛ هرگز در KPIهای live.

## ۷. Retention و نگهداری

| داده | سیاست پیشنهادی (فاز اول) | حذف/کاهش |
|---|---|---|
| `raw_payload` (فشرده) | نامحدود، تغییرناپذیر | فقط با تأیید مدیر/الزام قانونی: `tombstoned_at` + حذف `body_gzip`، نگه‌داشتن متادیتا/هش |
| `observation` | نامحدود (تاریخچهٔ مشاهده) | حداقل تا تصمیم بعدی هیچ حذفی نیست؛ در صورت حجم، `parsed_jsonb` قابل فشرده‌سازی/آرشیو |
| `job_snapshot` | نامحدود برای تغییرات معنادار؛ periodic_refresh با سقف | می‌توان periodic را به ۱ در روز/هفته محدود کرد |
| `job` / `company` / ابعاد | دائمی (soft status) | حذف فیزیکی ممنوع؛ آرشیو فقط پس از بازبینی |
| `crawl_run` و لاگ‌ها | متادیتا دائمی؛ payload خطاها طبق raw | — |
| `policy_note` | دائمی | سند حقوقی باید قابل ردیابی باشد |
| fixture (`data_origin='fixture'`) | قابل drop/بازتولید در هر زمان در DB dev | هرگز با live قاطی نمی‌شود |
| PII | فقط دادهٔ عمومی آگهی/سازمان؛ اطلاعات تماس شخصی جمع‌آوری نمی‌شود | در صورت ورود تصادفی: حذف/برچسب‌گذاری |

- **حجم:** به‌جای حذف، فشرده‌سازی gzip (x5–x10 برای HTML) و محتوامحوری (بدون تکرار body) پیشنهاد می‌شود؛ برآورد دقیق نیازمند ingest واقعی است و فعلاً `[UNKNOWN]`.
- **بکاپ:** متناسب با هدف PostgreSQL؛ در dev فعلی backup نداریم و data-dev قابل بازتولید است.

## ۸. Mapping از مدل فعلی (`job_posts`/`scrape_runs`) به مدل پیشنهادی

| فعلی | جدید |
|---|---|
| `job_posts.site` + `source_id` | `source.code` (fixture → source جدا) + `source_record` (`identity_method`: `external_id` یا `legacy_row_id` اگر source_id ساختگی بود) |
| `job_posts.raw_json` | `raw_payload` (بازسازی JSON از ستون) + `observation.parsed_jsonb` |
| `job_posts.first_seen_at/last_seen_at` | `source_record`/`job` همان + `observation` بر اساس تاریخ‌های موجود (نگه‌داشتن به‌عنوان `imported_at`) |
| `job_posts.is_active` | `job.status` (true→active، false→expired? فقط با شاهد historical؛ در migration dry-run هر ردیف با دلیل ثبت می‌شود) |
| `scrape_runs` | `crawl_run` (`mode` حدس نمی‌زند؛ `legacy_sqlite`) |
| `JobPost.skills` JSON | `job_skill` با alias mapping + `source_value_raw` |

**Rehearsal (پس از تأیید مدیر):** export SQLite → import به PostgreSQL dev در یک schema جدا → مقایسهٔ count/hash فیلدها و نمونه‌گیری ۱۰۰ ردیف → گزارش diff؛ production هرگز متصل نمی‌شود.

## ۹. طرح تست (Definition of Done فاز بعد)

1. **Unit — normalization:** `parse_salary` (ارقام فارسی/عربی، «میلیون تومان»، ranges، «از/تا/توافقی»، ساعتی/ماهانه/سالانه، صفر/خالی/متن نامفهوم)، `parse_date` (ISO، SQL-like، `YYYY-MM-DD HH:MM:SS` بدون offset، `validThrough` با am/pm، جلالی)، `clean_company_name`، `canonicalize_url`، unescape Karboom `employmentType`.
2. **Parser fixture tests:** برای هر منبعِ دارای fixture (`jobvision`, `karboom`, `quera`, `irantalent`, …) تست روی `docs/SITES/fixtures/*`؛ خروجی parse باید schema معتبر و `parser_version` ثبت‌شده بدهد. fixture‌ها فقط skeleton عمومی‌اند (هیچ داده تماس/PII) و به‌عنوان «شاهد live» استفاده نمی‌شوند.
3. **Idempotency:** دو بار ingest یکسان → یک `raw_payload` (همان sha256)، observation دوم با `is_meaningful_change=false`، هیچ `job_snapshot` جدید، هیچ رویداد lifecycle جدید.
4. **Provenance:** هر فیلد نرمال‌شده در `job` که غیر NULL است باید `observation_id`/`raw_path` قابل ردیابی داشته باشد؛ تست جامع‌بودن برای فیلدهای اجباری.
5. **Dedup:** مجموعهٔ مصنوعی ۲۰ موردی (یک آگهی در ۳ منبع با عنوان/شهر/شرکت یکسان → یک خوشه؛ آگهی متفاوت با عنوان مشابه → خوشهٔ `needs_review` یا بدون خوشه؛ fixture هرگز خوشه نمی‌شود؛ دو آگهی هم‌شرکت با عنوان متفاوت خوشه نمی‌شوند).
6. **Lifecycle:** شبیه‌سازی ۵ اجرای متوالی (حاضر/غایب/خطا/404/بازگشت) → دنبالهٔ رویدادها و وضعیت دقیق؛ خطای شبکه هیچ تغییری ایجاد نکند؛ «۴۵ روز» fallback درست کار کند.
7. **Fixture/live separation:** هر query تحلیلی پیش‌فرض باید `data_origin='live'` داشته باشد؛ تست که داده fixture در KPIها/خوشه‌ها/شمارش‌های گزارش سراسری ظاهر نمی‌شود.
8. **Retention/tombstone:** payload tombstone شده body ندارد اما metadata/hash باقی است؛ حذف فیزیکی `job` ممکن نیست (API/DB constraint).
9. **Policy gate:** `Source.enabled=true` بدون `policy_status='approved'` + PolicyNote تصمیم مدیر، در سرویس/تست رد شود؛ در dev هیچ منبع واقعی `enabled` نیست.
10. **Time (ADR-000):** همهٔ `*_at` UTC؛ تست تبدیل منبع بدون offset با `source_tz_assumed='Asia/Tehran'`؛ هیچ تستی به «امروز»ِ سیستم وابسته نباشد (زمان تزریقی).
11. **Migration rehearsal:** ایمپورت SQLite نمونهٔ fixture → گزارش count/diff؛ SQL معکوس/بازگشت؛ production URI در تست‌ها بلاک شود.
12. **دود (integration):** `docker compose -f docker-compose.dev.yml` با DB dev؛ داشبورد fixture هنوز کار کند؛ بعد از تأیید، schema جدید در dev migrate شود و تست‌های ۱–۱۲ در CI (بدون شبکه) اجرا شوند.

## ۱۰. تصمیم‌های منتظر مدیر (خلاصه)
1. اسکیمای مشترک + JSONB (`ADR-001`) یا schema-per-site.
2. retention نامحدود raw فشرده (یا سقف).
3. رفع اختلاف زمان/تاریخ مرجع (ADR-000).
4. مجوز منابع (JobVision/Karboom/Quera) — بدون آن‌ها `Source.enabled=false`.
5. PostgreSQL هدف (Supabase موجود یا محلی) و محل migration rehearsal.
6. تأیید طرح تست به‌عنوان Definition of Done.

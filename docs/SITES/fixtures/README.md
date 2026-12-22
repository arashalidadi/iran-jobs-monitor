# Sanitized structure fixtures (Phase 2)

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

These files are **key/type skeletons only** — no scraped values, no company names, no contact data, no
personal data. They were derived from the single observation requests recorded in
`../OBSERVATION_LOG.md` (2026-12-21 UTC) and are meant to pin the *shape* of each source's payload for
future parser tests and regression checks.

| file | source | what it pins |
|---|---|---|
| `jobvision_list.json` | `POST https://candidateapi.jobvision.ir/api/v1/JobPost/List` (pageSize=3) | envelope keys, `data.jobPosts[]` item keys, `data.filters` keys |
| `jobvision_detail.json` | `GET .../api/v1/JobPost/Detail?jobPostId=<id>` | full detail field tree (types only) |
| `irantalent_ld.json` | JobPosting JSON-LD on `/en/job/<slug>/<id>` | JSON-LD field tree |
| `quera_ld.json` | JobPosting JSON-LD on `/magnet/jobs/<shortid>` | JSON-LD field tree incl. `skills`, `validThrough` |
| `karboom_ld.json` | `JobPosting` + `BreadcrumbList` JSON-LD on `/jobs/<id>/<slug>` | JobPosting key/type tree + parser notes (block needs `json.loads(..., strict=False)`, `employmentType` is an HTML-escaped JSON string) |

Values are `"str"`, `"int"`, `"bool"`, `"float"`, `"NoneType"` (JSON null) or `{"__list_len__": n, "item": ...}`.
Fixtures must be refreshed from a new observation before writing assertions; they are **not** a licence to crawl.
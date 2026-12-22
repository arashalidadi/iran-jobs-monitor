# Phase 2 observation log — raw probe record

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

All requests were single, low-volume, unauthenticated `GET`/`POST` calls to public endpoints made
from the dev box on 2026-12-21 (UTC). User-Agent: `Mozilla/5.0 (X11; Linux x86_64) iran-jobs-monitor-research/1.0 (read-only policy audit; local-admin)`.
Per-host spacing: >= 1.5s; no retries, no concurrency, no header spoofing beyond a plain browser-like UA/Accept.
No login, no CAPTCHA solving, no proxy rotation. Bodies were saved outside the repo (scratch dir) and
are NOT committed; only the derived key/type skeletons in `fixtures/` are committed.

| UTC time | Host/slug | Method | URL | HTTP | Bytes | sha256[:12] |
|---|---|---|---|---|---|---|
| 2026-12-21T22:50:23Z | jobvision | GET | https://jobvision.ir/robots.txt | 200 | 185 | d980476af5c6 |
| 2026-12-21T22:50:23Z | jobinja | GET | https://jobinja.ir/robots.txt | 200 | 4071 | d6551208b210 |
| 2026-12-21T22:50:23Z | irantalent | GET | https://irantalent.com/robots.txt | 200 | 504 | 089ba0c7d0b2 |
| 2026-12-21T22:50:24Z | e-estekhdam | GET | https://e-estekhdam.com/robots.txt | 200 | 3693 | aca5e43297bd |
| 2026-12-21T22:50:25Z | iranestekhdam | GET | https://iranestekhdam.ir/robots.txt | 200 | 576 | f20c3a77aa6a |
| 2026-12-21T22:50:25Z | quera | GET | https://quera.org/robots.txt | 200 | 200 | a6b1e06cc3de |
| 2026-12-21T22:50:26Z | karboom | GET | https://karboom.io/robots.txt | 200 | 1220 | 616bb9701f4d |
| 2026-12-21T22:50:27Z | divar | GET | https://divar.ir/robots.txt | 200 | 92 | cf0415ac314e |
| 2026-12-21T22:50:27Z | sheypoor | GET | https://sheypoor.com/robots.txt | 200 | 121 | bd2109554fef |
| 2026-12-21T22:50:28Z | daneshkar | GET | https://daneshkar.net/robots.txt | 200 | 145 | a95c4753f705 |
| 2026-12-21T22:51:32Z | jobvision | GET | https://jobvision.ir/ | 200 | 329751 | 7e79f5c8aaa0 |
| 2026-12-21T22:51:33Z | jobinja | GET | https://jobinja.ir/ | 200 | 4071 | d6551208b210 |
| 2026-12-21T22:51:33Z | irantalent | GET | https://www.irantalent.com/ | 200 | 400000 | f05071c9970e |
| 2026-12-21T22:51:34Z | e-estekhdam | GET | https://www.e-estekhdam.com/ | 200 | 8933 | d7a3933f7406 |
| 2026-12-21T22:51:35Z | iranestekhdam | GET | https://iranestekhdam.ir/ | 200 | 132402 | ee07d23d7a46 |
| 2026-12-21T22:51:36Z | quera | GET | https://quera.org/ | 200 | 400000 | 0e8d80d419fa |
| 2026-12-21T22:51:37Z | karboom | GET | https://karboom.io/ | 200 | 103714 | 1a9c5f68841b |
| 2026-12-21T22:51:38Z | divar | GET | https://divar.ir/ | 200 | 204302 | 2a59c1b26eb4 |
| 2026-12-21T22:51:38Z | sheypoor | GET | https://www.sheypoor.com/ | 200 | 272843 | 66156edb35df |
| 2026-12-21T22:51:39Z | daneshkar | GET | https://daneshkar.net/ | 200 | 400000 | 60c512054920 |
| 2026-12-21T22:52:35Z | jobvision | GET | https://jobvision.ir/sitemap.xml | 200 | 749 | bd1a0d907a07 |
| 2026-12-21T22:52:36Z | irantalent | GET | https://www.irantalent.com/sitemap.xml | 200 | 867 | 05794e81f214 |
| 2026-12-21T22:52:36Z | e-estekhdam | GET | https://www.e-estekhdam.com/sitemap/jobposts.xml | 200 | 839 | 1a8a24344625 |
| 2026-12-21T22:52:37Z | iranestekhdam | GET | https://iranestekhdam.ir/sitemap-ads.xml | 200 | 804 | 8326b79de160 |
| 2026-12-21T22:52:38Z | quera | GET | https://quera.org/sitemap.xml | 200 | 529 | eb80679292c1 |
| 2026-12-21T22:52:39Z | karboom | GET | https://karboom.io/sitemap.xml | 200 | 726 | 55e2c5b1ac36 |
| 2026-12-21T22:52:40Z | daneshkar | GET | https://daneshkar.net/sitemap.xml | 200 | 1040 | 2eef763bbb17 |
| 2026-12-21T22:53:41Z | jobvision | GET | https://jobvision.ir/jobs | 200 | 330250 | 6bfb1719ceb4 |
| 2026-12-21T22:53:42Z | irantalent | GET | https://www.irantalent.com/en/jobs | 200 | 400000 | b93fd90d7465 |
| 2026-12-21T22:53:43Z | e-estekhdam | GET | https://www.e-estekhdam.com/jobs | 200 | 8933 | d7a3933f7406 |
| 2026-12-21T22:53:44Z | iranestekhdam | GET | https://iranestekhdam.ir/%D8%A7%D8%B3%D8%AA%D8%AE%D8%AF%D8%A7%D9%85-%D9%87%D8%A7%DB%8C-%D8%AC%D8%AF%DB%8C%D8%AF | 200 | 400000 | 2f9f91f51f33 |
| 2026-12-21T22:53:45Z | quera | GET | https://quera.org/magnet/jobs | 200 | 400000 | 4d022e475183 |
| 2026-12-21T22:53:47Z | karboom | GET | https://karboom.io/jobs | 200 | 138239 | 73d079b3f935 |
| 2026-12-21T22:53:48Z | sheypoor | GET | https://www.sheypoor.com/s/tehran/jobs | 200 | 400000 | 3813890ee14f |
| 2026-12-21T22:53:50Z | daneshkar | GET | https://daneshkar.net/jobs | 200 | 400000 | 7c6d2536bc78 |
| 2026-12-21T22:53:51Z | divar | GET | https://divar.ir/s/tehran | 200 | 400000 | 28aa8a286f11 |
| 2026-12-21T22:55:57Z | divar | GET | https://divar.ir/s/tehran/jobs | 200 | 400000 | c3d25a75f01b |
| 2026-12-21T22:55:57Z | daneshkar | GET | https://daneshkar.net/jobs-sitemap.xml | 200 | 15410 | 6a250d476269 |
| 2026-12-21T22:55:58Z | e-estekhdam | GET | https://www.e-estekhdam.com/sitemap/jobposts/1.xml.gz | 200 | 400000 | b4cecd9c3fa4 |
| 2026-12-21T22:55:59Z | iranestekhdam | GET | https://iranestekhdam.ir/sitemap-pages.xml | 200 | 125 | 953b0ef4110e |
| 2026-12-21T22:55:59Z | irantalent | GET | https://www.irantalent.com/en/job/horeca-sales-manager/189791 | 200 | 372834 | 8b1a738cde89 |
| 2026-12-21T22:56:01Z | karboom | GET | https://karboom.io/jobs/rxlely/%DA%A9%D8%A7%D8%B1%D8%B4%D9%86%D8%A7%D8%B3-%D9%81%D8%B1%D9%88%D8%B4 | 200 | 84261 | d04856273691 |
| 2026-12-21T22:56:02Z | quera | GET | https://quera.org/magnet/jobs/dk6w6 | 200 | 286475 | a1c4672f6bbc |
| 2026-12-21T22:58:13Z | iranestekhdam | GET | https://iranestekhdam.ir/%D8%A7%D8%B3%D8%AA%D8%AE%D8%AF%D8%A7%D9%85-%D8%A8%D8%A7%D9%86%DA%A9-%D8%B3%DB%8C%D9%86%D8%A7 | 200 | 96675 | 39cf3cb7e15c |
| 2026-12-21T22:58:14Z | sheypoor | GET | https://www.sheypoor.com/v/%D8%A2%D8%B4%D9%BE%D8%B2-%D8%AE%D8%A7%D9%86%D9%85-%D8%AC%D9%88%D8%A7%D9%86-469799439.html | 200 | 158808 | df5ef64ddd18 |
| 2026-12-21T22:58:15Z | daneshkar | GET | https://daneshkar.net/jobs/category/programming | 200 | 400000 | db973753833b |
| 2026-12-21T22:59:23Z | jobvision | POST | https://candidateapi.jobvision.ir/api/v1/JobPost/List | 200 | 11121 | 69843c9006e5 |
| 2026-12-21T23:00:22Z | jobvision | GET | https://jobvision.ir/terms | 200 | 149628 | 3e6d4b12553e |
| 2026-12-21T23:00:25Z | jobvision | GET | https://jobvision.ir/privacy-policy | 200 | 135436 | ec022a62c192 |
| 2026-12-21T23:00:26Z | irantalent | GET | https://www.irantalent.com/en/terms-and-conditions | 200 | 323417 | 5f8d0a690cc2 |
| 2026-12-21T23:00:27Z | irantalent | GET | https://www.irantalent.com/en/privacy-and-policy | 200 | 304027 | 1e21dfc7fdbc |
| 2026-12-21T23:00:28Z | quera | GET | https://quera.org/terms | 200 | 27410 | 97290f9a39ad |
| 2026-12-21T23:00:29Z | karboom | GET | https://karboom.io/terms-and-conditions | 200 | 38509 | 0aee0a308af3 |
| 2026-12-21T23:00:30Z | daneshkar | GET | https://daneshkar.net/common-sitemap.xml | 200 | 1262 | 5bc3a0494b13 |
| 2026-12-21T23:00:30Z | iranestekhdam | GET | https://iranestekhdam.ir/sitemap-static-pages.xml | 200 | 1823 | 9ec956712e75 |
| 2026-12-21T23:02:03Z | divar | GET | https://divar.ir/help | 200 | 2640 | 29f5b580ec9d |
| 2026-12-21T23:02:03Z | sheypoor | GET | https://www.sheypoor.com/faq | 200 | 88602 | 50f7f1bc7347 |
| 2026-12-21T23:02:04Z | e-estekhdam | GET | https://www.e-estekhdam.com/sitemap/index.xml | 200 | 2207 | 472a8ebe0f07 |
| 2026-12-21T23:02:17Z | divar | GET | https://divar.ir/sitemap.xml | 404 | 0 | ceb91cb4b834 |
| 2026-12-21T23:02:18Z | divar | GET | https://divar.ir/about | 200 | 228106 | 522ef883b021 |
| 2026-12-21T23:02:18Z | sheypoor | GET | https://www.sheypoor.com/terms | 404 | 0 | 3b99456deaf0 |
| 2026-12-21T23:02:19Z | e-estekhdam | GET | https://www.e-estekhdam.com/sitemap/static/1.xml | 200 | 8289 | cc65a0cc8830 |
| 2026-12-21T23:04:34Z | jobvision | GET | https://candidateapi.jobvision.ir/robots.txt | 200 | 53 | a5617db4a875 |

## Requests per host

| slug | requests |
|---|---|
| jobvision | 8 |
| irantalent | 7 |
| e-estekhdam | 7 |
| iranestekhdam | 7 |
| divar | 7 |
| daneshkar | 7 |
| quera | 6 |
| karboom | 6 |
| sheypoor | 6 |
| jobinja | 2 |

Total: 63 requests across 10 primary domains + `candidateapi.jobvision.ir` (1 robots.txt + 1 List + 1 Detail).

## Notable non-200 / blocked observations

- `jobinja.ir` — `robots.txt` and `/` both returned HTTP 200 with an identical 4,071-byte bot-challenge page (`sha256[:12]=d6551208b210`, script `AR_SiteKey`, text "Checking your browser before accessing the website"). Treated as a bot wall: **no further requests were made to jobinja.ir** and no bypass was attempted.
- `https://divar.ir/sitemap.xml` — HTTP 404.
- `https://www.sheypoor.com/terms` — HTTP 404 (terms URL not discovered).
- `https://iranestekhdam.ir/sitemap-pages.xml` — HTTP 200, empty `<sitemapindex>`.
- `https://candidateapi.jobvision.ir/robots.txt` — HTTP 200, body allows only `/api/v1/JobPost/List` and disallows `/`.
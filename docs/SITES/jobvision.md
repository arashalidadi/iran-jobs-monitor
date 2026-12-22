# تحلیل منبع: JobVision (جاب‌ویژن)

> ⚠️ **PROVISIONAL** — شواهد زندهٔ این سند در ۲۰۲۶-۱۲-۲۱/۲۲ UTC (ساعت سیستم) ثبت شده‌اند، در حالی که تاریخ مرجع پروژه ۱۴ دسامبر ۲۰۲۶ است و اختلاف زمان حل نشده است (نگاه کنید به `docs/ADR/ADR-000-time-baseline-and-provisional-evidence.md`). این شواهد مبنای تصمیم قطعی دربارهٔ انقضا، تازگی یا مجوز نیستند.

**دامنه canonical:** `https://jobvision.ir` (API: `candidateapi.jobvision.ir`)
**آخرین مشاهدهٔ زنده:** ۲۰۲۶-۱۲-۲۱، ۲۲:۵۰–۲۳:۰۰ UTC (جزئیات هر درخواست در `OBSERVATION_LOG.md`)
**وضعیت پشتیبانی کد:** connector موجود در `app/scraper/jobvision.py` — ادعای پوشش کامل دادهٔ سایت نمی‌شود.
**نتیجهٔ موقت:** **Conditional** — از نظر غنای داده و زیرساخت بهترین گزینه است، اما دو مانع سیاستی صریح دارد که تصمیم مدیر لازم است (بخش G).

> این پرونده کد موجود (`[REPO]`) را از شواهد زنده (`[OBSERVED]`) جدا نگه می‌دارد. هر endpoint برچسب منبع دارد.

## A. هویت
- برند: جاب‌ویژن؛ صاحب/اپراتور طبق شرایط استفاده: «رایان ورانگر» [DOC: `https://jobvision.ir/terms`, 2026-12-21].
- صفحهٔ اصلی: HTTP 200, 329,751 بایت، `lang="fa"`, canonical `https://jobvision.ir`, عنوان: «استخدام - بزرگترین سایت کاریابی ایران (آذر 1405) | جاب‌ویژن» [OBSERVED].
- توضیح متای صفحه اصلی به «۶۵ هزار آگهی شغلی» اشاره می‌کند [OBSERVED]؛ این یک ادعای متا است، نه شمارش ما.
- دامنه‌های مرتبط مشاهده‌شده در HTML صفحه: `employer.jobvision.ir`, `candidateapi.jobvision.ir`, `basedataapi.jobvision.ir`, `account.jobvision.ir` [OBSERVED].
- **شمارش زنده:** پاسخ `JobPost/List` مقدار `data.jobPostCount = 67,028` را در ۲۰۲۶-۱۲-21T22:59:23Z برگرداند [OBSERVED]. عدد ۷۸٬۶۵۶ نقل‌شدهٔ مدیر است و در این فاز مستقلاً تأیید/رد نشد؛ این دو عدد معیار متفاوتی دارند (یکی count API عمومی در لحظه، دیگری گزارش مدیر) و هر دو ثبت می‌شوند.

## B. سیاست و دسترسی
### robots.txt
- `https://jobvision.ir/robots.txt` (HTTP 200، ۱۸۵ بایت، 2026-12-21): قاعده‌های مؤثر: `disallow: *?*`, `*utm_*`, `*/Login/*`؛ `Allow: *.js`, `*.css`؛ Sitemap: `/sitemap.xml` و `/blog/sitemap_index.xml` [OBSERVED].
- `https://candidateapi.jobvision.ir/robots.txt` (HTTP 200، ۵۳ بایت، 2026-12-21): این هاست **تنها** `/api/v1/JobPost/List` را allow می‌کند و `Disallow: /` دارد [OBSERVED]. یعنی خودِ سیاست robots این هاست، مسیر `JobPost/Detail` را برای خزنده‌ها باز نمی‌گذارد. این نکته باید در تصمیم مدیر لحاظ شود، چون connector فعلی production از Detail استفاده می‌کند.

### شرایط استفاده و حریم خصوصی
- `https://jobvision.ir/terms` (HTTP 200، 2026-12-21) — بندهای مرتبط:
  - سرویس فقط برای اتصال کارجو و کارفرما معرفی شده و تابع قوانین جاری ایران است [DOC].
  - به کارفرما «حق محدود، فسخ‌پذیر و غیرانحصاری» برای دسترسی و استفاده صرفاً جهت جذب نیرو داده می‌شود و اجازهٔ دانلود «یک کپی» تنها برای همان استفادهٔ شخصی [DOC].
  - **بند کلیدی:** کاربران مجاز نیستند داده‌هایی از سایت را «که به وسیله برنامه قابل خواندن است» یا هر فرمت دیگری که بخش قابل‌توجهی از داده‌های سایت را شامل شود، برای نمایش، انتشار یا فروش تجاری تهیه و استخراج کنند؛ همچنین انتقال/ذخیرهٔ داده در شبکه‌ای برای استفاده بیش از یک کاربر، مگر با **مجوز کتبی قبلی** از جاب‌ویژن ممنوع شده است [DOC].
  - بندهای کپی/توزیع/انتشار محتوای سایت و ایجاد آثار مشتق هم ممنوع شده‌اند [DOC].
- `https://jobvision.ir/privacy-policy` (HTTP 200، 2026-12-21) — آگهی‌ها برای همه حتی کاربران ثبت‌نام‌نکرده قابل مشاهده‌اند؛ سیاست، جمع‌آوری IP/کوکی/اطلاعات فنی و اشتراک‌گذاری محدود با ثالث برای امنیت و بهبود خدمات را توضیح می‌دهد [DOC].

**خوانش حقوقی:** این بندها به‌روشنی «استخراج برنامه‌ای انبوه و استفادهٔ تجاری بدون مجوز کتبی» را ممنوع می‌کنند. robots.txt به‌تنهایی مجوز نیست و در اینجا حتی خود robots هاست API هم Detail را می‌بندد. ادامهٔ جمع‌آوری تجاری بدون مجوز کتبی ریسک قراردادی دارد → نیازمند تصمیم صریح مدیر.

## C. سطوح عمومی
| سطح | آدرس | وضعیت | برچسب |
|---|---|---|---|
| Listing (API) | `POST https://candidateapi.jobvision.ir/api/v1/JobPost/List` | HTTP 200، `isSuccess:true`, `data.jobPosts[]` len=3, `data.jobPostCount:67028`, `data.filters` (keyword/jobCategory/locationWrapper/workExperiences/salaries/workTypes/seniorityLevels/jobPostPublishTime/industries/company/benefits/remote), `data.searchId`, `data.hasSalaryHistogram` | [OBSERVED: 2026-12-21T22:59:23Z] |
| Detail (API) | `GET .../api/v1/JobPost/Detail?jobPostId={id}` | HTTP 200، ۱۸٬۷۴۶ بایت، ۴۰ کلید سطح `data` (فهرست پایین) | [OBSERVED: 2026-12-21] |
| Listing (HTML) | `https://jobvision.ir/jobs` | HTTP 200، ۳۳۰٬۲۵۰ بایت، اما **کارت آگهی در HTML سرور نیست** (نتیجهٔ کلاینتی؛ از `List` API استفاده می‌کند) | [OBSERVED] |
| صفحهٔ دسته | `https://jobvision.ir/jobs/category/<slug>` (مثل `programming-and-software`) | لینک‌های آن در صفحهٔ اصلی دیده شد | [OBSERVED] |
| Sitemap | `https://jobvision.ir/sitemap.xml` | ایندکس → `jobposts-1.xml.gz`, `jobposts-2.xml.gz`, `companies-1.xml.gz`, `companies-2.xml.gz`, `governmental-companies.xml.gz`, `education-field-selection.xml.gz`, `sitemap.jobs.xml.gz`, `sitemap.jobvision.xml.gz` | [OBSERVED] |
| صفحهٔ شرکت (API) | `GET https://candidateapi.jobvision.ir/api/v1/Company/Details?companyId={id}` | [REPO: `PROJECT_MEMORY.md` §8] — در این فاز دوباره تست نشد | [REPO] |
| ساختار داده در HTML | JSON-LD صفحهٔ اصلی: `FAQPage`, `Organization` (بدون `JobPosting`) | [OBSERVED] |

**ترتیب مسیر Detail (فقط اعلام‌شده، برای تأیید مدیر):** Detail در same API هاست قرار دارد که robots آن `Disallow: /` است.

### کلیدهای `data` در Detail (ساختار، بدون مقدار)
`academicRequirements, activationTime, benefits, businessTrip, company, description, expireTime, firstActivationTime, gender, hasSalaryHistogram, id, indexable, industry, insightApplicationCount, isBlueCollarJob, isExpired, isInternship, isPersian, isRemote, isUrgent, jobCategories, jobFairInfo, labels, languageRequirements, linkOutAddress, location, requiredAcademicHistory, requiredAgeMax, requiredAgeMin, requiredRelatedExperienceYears, salary, seniorityLevel, shouldDoneMilitaryService, skills, softwareRequirements, suitableForDisabled, title, typeId, userJobPostInfo, version, workDays, workType`

### کلیدهای آیتم List (ساختار)
`id, title, isPersian, score, itemIndex, searchPositionCoefficient, labelDetails, userJobPostInfo{...}, properties{isInternship,isRemote,isUrgent,requiredRelatedExperienceYears,suitableForDisabled,salaryCanBeShown,isCheckingResumes,typeId,linkOutAddress,isBlueCollarJob}, company{id,nameFa,nameEn,hasPicture,logoFileId,logoUrl,pageUrl,isEmployerResponsive,isFamous,isGovernmentalCompany,companyScore}, location{country,province,city,region → {id,titleFa,titleEn,urlTitle,citySize,...}}, jobCategories[{id,titleFa,titleEn}], benefits[{id,titleFa,titleEn}], workType{...}, seniorityLevel{...}, salary{id,titleFa,titleEn,min,max}, industry{...}, gender{...}, labels[], firstActivationTime/activationTime/expireTime{date,beautifyFa,beautifyEn,passedDays,daysLeftUntil,isExpired}`

فیکسچر ساختاری: `fixtures/jobvision_list.json`, `fixtures/jobvision_detail.json`.

## D. رفتار
- Pagination: `pageSize` + `requestedPage` (سرور مقداری `currentPage`, `pageSize` را echo می‌کند) [OBSERVED]. `sortBy=0` = جدیدترین [REPO].
- فیلترها: آبجکت `filters` در پاسخ و کلیدهایش نشان می‌دهد فیلترهای دسته/مکان/سابقه/حقوق/نوع همکاری/ارشدیت/زمان انتشار/صنعت/شرکت/مزایا/remote پشتیبانی می‌شوند؛ شکل دقیق درخواست فیلتر برای هر کدام آزموده نشد [OBSERVED (وجود کلیدها) / UNKNOWN (semantics هر فیلتر)].
- شناسه پایدار: `id` عددی (نمونه‌های مشاهده‌شده: 1670191، 1670187، 1670186) [OBSERVED].
- URL عمومی آگهی: الگوی `/jobs/{id}/{slug}` از اسناد مخزن [REPO]؛ در این فاز URL آگهی از HTML تأیید نشد چون listing کلاینتی است.
- تاریخ‌ها: هر سه زمان `firstActivationTime`, `activationTime`, `expireTime` هم تاریخ ISO و هم رشتهٔ زیبا دارند؛ `expireTime` شامل `isExpired` و `daysLeftUntil` است [OBSERVED].
- Archive/history: هیچ سطح تاریخی عمومی مشاهده نشد [UNKNOWN].
- update cadence: [REPO] scheduler چهار بار در روز اجرا می‌شود؛ نرخ تغییر خود سایت اندازه‌گیری نشد [UNKNOWN].
- حساسیت به burst: [REPO] گزارش شده List API به درخواست پشت‌سرهم با ۵۰۰/`isSuccess:false` پاسخ می‌دهد؛ در این فاز فقط یک درخواست POST ارسال شد و ۲۰۰ برگشت [REPO + OBSERVED].

## E. ماتریس پوشش داده
`coverage` فقط جایی نوشته شده که اندازه‌گیری شده باشد؛ **در این فاز پوشش درصدی روی داده اندازه‌گیری نشد** (نیاز به DB/نمونهٔ حجیم که در دامنهٔ Phase 2 نیست).

| حوزه | مسیر در منبع | کلید خام | هدف نرمال‌شده (نامزد) | نوع/واحد/زبان | nullable | برچسب | fixture |
|---|---|---|---|---|---|---|---|
| شناسه | List/Detail `data` | `id` (Detail `data.id`) | `job.source_external_id` | int | no | [OBSERVED] | jobvision_*.json |
| عنوان | List `jobPosts[].title` / Detail `data.title` | `title` | `job.title` | str, fa | yes | [OBSERVED] | ✓ |
| شرکت | List `company{id,nameFa,nameEn,logoUrl,pageUrl,isGovernmentalCompany,companyScore}` / Detail `company` | `company.*` | `company` + `job_source_link` | obj; fa/en | `nameEn` ممکن است خالی | [OBSERVED] | ✓ |
| مکان | `location.{country,province,city,region}` | `titleFa/titleEn/urlTitle/citySize` | `location` (استان/شهر/منطقه) | obj; fa/en | region ممکن است null | [OBSERVED] | ✓ |
| حقوق | `salary{min,max,titleFa,titleEn,id}` (میلیون تومان طبق [REPO]) | `salary.*` | `compensation` + واحد/دوره | int + label | بله — در List فقط وقتی `salaryCanBeShown` | [OBSERVED structure / REPO unit] | ✓ |
| نوع همکاری | `workType{titleFa,titleEn}` | `workType.*` | `employment_type` | obj; fa/en | yes | [OBSERVED] | ✓ |
| دورکاری/کارآموزی/فوری | `properties.isRemote/isInternship/isUrgent/isBlueCollarJob` | `properties.*` | `work_mode`, `flags` | bool | no | [OBSERVED] | ✓ |
| ارشدیت | `seniorityLevel{titleFa,titleEn,id}` | `seniorityLevel.*` | `seniority` | obj | yes | [OBSERVED] | ✓ |
| دسته‌بندی | `jobCategories[]` (Detail: `jobCategories`), `industry{titleFa,titleEn}` | `jobCategories[]`, `industry` | `category_mapping` | list of obj | دستهٔ دوم به بعد ممکن است خالی | [OBSERVED] | ✓ |
| مزایا | `benefits[]` | `benefits` | `benefit` | list obj; fa/en | yes | [OBSERVED] | ✓ |
| جنسیت | `gender{titleFa,titleEn}` | `gender.*` | `gender_constraint` | obj | yes | [OBSERVED] | ✓ |
| سابقهٔ لازم | `properties.requiredRelatedExperienceYears` (List) / Detail `requiredRelatedExperienceYears` | — | `experience_years_required` | int | بله | [OBSERVED] | ✓ |
| تحصیلات | Detail `academicRequirements`, `requiredAcademicHistory` | — | `education_requirement` | list/obj | بله | [OBSERVED] | ✓ |
| مهارت‌ها | Detail `skills[]`, `softwareRequirements[]`, `languageRequirements[]`, `requiredKnowledge[]` | — | `skill` + `job_skill` | list obj; fa/en | بله | [OBSERVED] | ✓ |
| سن/سربازی/معلولیت | Detail `requiredAgeMin/Max`, `shouldDoneMilitaryService`, `suitableForDisabled` | — | `eligibility` | int/bool | بله | [OBSERVED] | ✓ |
| روزهای کاری/سفر کاری | Detail `workDays`, `businessTrip` | — | `work_schedule` | obj | بله | [OBSERVED] | ✓ |
| شرح | Detail `description` (HTML طبق [REPO]) | `description` | `job.description_raw/html` | str/html; fa | yes | [OBSERVED] | ✓ |
| تاریخ‌ها | `firstActivationTime/activationTime/expireTime` | `*.date`, `isExpired`, `daysLeftUntil` | `job.first_published_at`, `expires_at`, lifecycle | ISO str | yes | [OBSERVED] | ✓ |
| وضعیت | Detail `isExpired`, `version`, `indexable`, `insightApplicationCount` | — | `job.status`, `job_metrics` | bool/int | no/بله | [OBSERVED] | ✓ |
| لینک درخواست | `linkOutAddress` (List properties / Detail) | — | `application_link` | str/null | بله | [OBSERVED] | ✓ |
| payload خام | کل پاسخ List/Detail | — | `raw_payload` | JSON | no | [OBSERVED] | ✓ |
| سابقهٔ تغییر/تاریخچه | — | — | `job_snapshot`, `crawl_event` | — | — | [REPO: مدل فعلی فقط `raw_json` دارد] | — |

## F. سیاست جمع‌آوری پیشنهادی (در صورت تأیید مدیر)
1. **discovery** فقط از `jobPosts[].id` در List (یا تفاضل sitemap `jobposts-*.xml.gz`)؛ **enrichment** جدا و صف‌دار برای Detail/Company.
2. نرخ: حداکثر ۱ درخواست هر ۲–۳ ثانیه، صفحه‌اندازه کوچک (۳۰)، حداکثر چند صفحه در هر اجرا؛ توقف فوری روی 403/429/5xx تکراری.
3. retry با backoff نمایی و سقف ۳ تلاش؛ هیچ تلاش برای دور زدن محدودیت (تغییر UA برای فرار از بلاک، پروکسی چرخشی و ...).
4. checkpoint بر اساس `id` و `requestedPage`؛ idempotent بر `(site, id)`؛ ذخیرهٔ payload خام هر بار مشاهدهٔ تغییریافته.
5. قبل از هر افزایش نرخ: benchmark کوچک و مقایسهٔ نرخ خطا.
6. **پیش‌شرط:** روشن‌شدن مجوز کتبی برای Detail و برای استفادهٔ تجاری از داده (بخش G).

## G. تصمیم و ریسک
**تصمیم موقت: Conditional.**
- مزیت‌ها [OBSERVED]: ساختار داده بسیار غنی (۴۰ کلید Detail + سطوح List شامل حقوق، جنسیت، مزایا، مهارت‌ها، تحصیلات، سن، سربازی، روزهای کاری)، شناسهٔ عددی پایدار، sitemap تفکیک‌شده برای آگهی و شرکت، پاسخ JSON تمیز با فیلترها، شمارش زنده (~۶۷ هزار در لحظهٔ مشاهده).
- **مانع ۱ (سیاست/Terms):** بند صریح منع استخراج دادهٔ برنام‌خوان برای نمایش/انتشار/فروش تجاری بدون مجوز کتبی [DOC].
- **مانع ۲ (robots هاست API):** `Disallow: /` به‌جز `JobPost/List` [OBSERVED] — یعنی Detail از نگاه robots مجاز نیست در حالی که connector production از آن استفاده می‌کند.
- هزینهٔ مهندسی: connector و pipeline فعلی موجود است؛ هزینهٔ اصلی cleanup/حقوقی است نه فنی.
- fixture لازم: دو فیکسچر ساختاری موجود است؛ برای تست parser باید یک نمونهٔ کوچک sanitized از List و Detail (با تأیید مدیر) ذخیره شود.

## پرسش‌های باز (فقط مدیر می‌تواند پاسخ دهد)
1. آیا مجوز کتبی یا توافق با جاب‌ویژن برای جمع‌آوری/استفادهٔ تجاری وجود دارد یا قابل مذاکره است؟ بدون آن، ادامهٔ جمع‌آوری این منبع با ریسک قراردادی همراه است.
2. جمع‌آوری مجاز است یا موقتاً متوقف شود تا تعیین تکلیف حقوقی (فعال‌بودن pipeline خط A در حال حاضر تابع تصمیم مدیر است)؟
3. تفاوت عدد ۶۷٬۰۲۸ (count API عمومی در ۲۰۲۶-۱۲-۲۱) با ۷۸٬۶۵۶ (گزارش مدیر) چگونه توضیح داده می‌شود؟ (برای فاز migration لازم است، نه برای این فاز.)
# سیاست و پرامپت اجرایی ایجنت سرور — شروع فاز تحلیل منابع (Phase 2)

**وضعیت:** متن آمادهٔ ارسال به ایجنتی که روی Ubuntu و به ریپوی سرور دسترسی دارد.
**هدف این مرحله:** تحلیل مستند و evidence-backed منابع، نه تغییر نرم‌افزار یا دیپلوی.
**مرجع اولویت‌ها:** متمم جاری `docs/PROJECT_GOALS.md` مورخ ۱۴ دسامبر ۲۰۲۶ و این سیاست؛ تصمیم‌های تجاری/هدف‌های مدیر از پرامپت عمومی یا یادداشت‌های قدیمی اولویت دارند.

---

## بخش A — سیاست عملیاتی لازم‌الاجرا

### اصل صفر: production را از workspace توسعه جدا کن

- سرویس فعلی روی `http://2.26.0.137:8050/` production در حال استفاده است. ممکن است همان پوشه/working tree روی سرور منبع اجرای Docker/systemd باشد.
- در شروع، فقط وضعیت را **read-only** تشخیص بده. مشخص کن process/container از چه مسیر و commitی اجرا می‌شود؛ هیچ config، فایل، دیتابیس یا container را تغییر نده.
- روی پوشه‌ای که سرویس زنده از آن اجرا می‌شود edit، checkout، reset، clean، pull، build، restart، stop یا deploy انجام نده.
- checkout توسعه باید clone جدا از GitHub در مسیر مجزا باشد؛ برای نمونه `/home/duna/iran-jobs-monitor-dev` (پس از بررسی خالی/مناسب بودن مسیر). چون مدیر خواسته توسعه روی همان سرور ولی کاملاً جدا باشد، می‌توان پس از audit فقط‌خواندنی، stack توسعهٔ مستقل ساخت؛ این مجوز به هیچ وجه اجازهٔ تغییر stack تولید نیست.
- قبل از clone، وضعیت branch/commit تولید را فقط بخوان و ثبت کن. clone را صریحاً روی `arena/c7ff8990-iran-jobs-monitor` بگیر؛ هیچ‌وقت در `/home/duna/iran-jobs-monitor` checkout/pull/reset نکن. اگر branch وجود ندارد یا clone به commit مورد انتظار نمی‌رسد، متوقف شو و گزارش بده. هر تفاوت branch با main را گزارش کن؛ خودسرانه merge/rebase نکن.
- مسیر repo، Docker Compose project name، container names، network، volume و database توسعه باید از production مستقل باشند. Compose را پیش از اجرا audit کن؛ `container_name`, volumeهای نام‌دار/host bind، networkهای مشترک، project name یا مسیرهای ثابت می‌توانند جداسازی را نقض کنند. هیچ volume یا database تولیدی را به stack توسعه mount/connect نکن و هیچ volume ناشناخته‌ای را پاک نکن.
- **شاخه را حدس نزن و عوض نکن.** ابتدا `git status --short --branch`, `git branch --show-current`, `git rev-parse HEAD` را بخوان. اگر شاخه/commit مورد انتظار `arena/c7ff8990-iran-jobs-monitor` یا وضعیت مجاز در محیط موجود نیست، متوقف شو و گزارش بده؛ به `main` یا شاخه دیگری switch/push نکن. اگر branch از راه مجاز در دسترس نیست، فقط audit read-only انجام بده و تغییر فایل را انجام نده.
- در هیچ شرایطی برای شروع تحلیل نیازی به restart یا خواندن/نوشتن دیتابیس عملیاتی نیست.

### کارهای ممنوع در این مرحله

- تغییر/ساخت/مهاجرت/حذف schema یا داده در SQLite، PostgreSQL یا Supabase.
- اجرای `scrape_once`, backfill, `fill_details`, crawler آزمایشی یا load test روی سایت‌ها/production DB.
- تغییر هر فایل/تنظیم Docker یا `.env` در مسیر تولید، یا هر تغییر در systemd، firewall، nginx، DNS یا secrets.
- توقف/ری‌استارت/ساخت مجدد کانتینرهای `jobs-dashboard` و `jobs-scheduler`، یا هر سرویس دیگر موجود.
- اجرای scheduler/crawler در stack توسعه یا اتصال آن به DB تولید؛ این کار می‌تواند باعث جمع‌آوری تکراری و دستکاری داده شود. scheduler در dev خاموش بماند مگر مدیر بعداً با DB آزمایشی جداگانه صریحاً تأیید کند.
- bind کردن سرویس توسعه روی همهٔ interfaceها، استفاده از پورت 8050، یا بازکردن پورت در firewall. پورت‌های 80/443 و سرویس‌هایشان دست‌نخورده بمانند.
- استفاده از proxy rotation، CAPTCHA solving، دور زدن login/paywall/403/429/IP restrictions/rate limits یا دسترسی غیرمجاز.
- بارگذاری دیتابیس، آگهی خام، اطلاعات شخصی، token، password، `.env` یا log حساس در Google/Notion/Linear/chat.
- ساخت ادعای «پشتیبانی‌شده» یا «۱۰۰٪ پوشش» بدون مدرک و تست مجاز.

### آنچه مجاز است

- خواندن اسناد و کد repo و تهیه گزارش محلی.
- بررسی عمومی و کم‌فشار صفحات سیاست، robots.txt، sitemap و مستندات رسمی هر سایت، فقط اگر دسترسی مجاز است.
- درخواست‌های عادی و کم‌تعداد GET به محتوای عمومی، پس از بررسی Terms/robots و بدون دور زدن کنترل‌ها؛ محدودیت نرخ محافظه‌کارانه رعایت شود. اگر وضعیت مجوز، rate limit یا دسترسی نامعلوم است: **متوقف شو، سؤال/ریسک را ثبت کن، آزمایش نکن.**
- ثبت URL منبع، زمان UTC، روش مشاهده، status code و نمونهٔ sanitized کوچک. هیچ داده شخصی/حساس غیرضروری را نگه ندار.
- تکمیل/اصلاح اسناد `docs/SITES/<site>.md` در checkout ایزوله و شاخه مجاز، فقط بر پایه شواهد.

---

## بخش B — پرامپت آمادهٔ ارسال به ایجنت سرور

```text
تو مهندس ارشد داده/پلتفرم این محصول هستی. مأموریت: (۱) آماده‌سازی checkout و محیط توسعهٔ کاملاً جدا و فقط داخلی روی همین سرور، سپس (۲) تحلیل جداگانهٔ منابع استخدام و بازار کار ایران و نوشتن اسناد evidence-backed. محیط توسعه به معنی استقرار عمومی یا دست‌کاری production نیست. فعلاً feature code، دیتابیس محصول، migration، crawl یا ingest را اجرا نکن.

## هدف محصول و تقدم اسناد
هدف تجاری بلندمدت: ساخت یک پلتفرم پایدار برای گردآوری مجاز، نگهداری خام و قابل‌ردیابی، ایندکس و تحلیل آگهی‌های شغلی، شرکت‌ها و اطلاعات عمومیِ مرتبط با کار در ایران. در آینده ممکن است خدمات کاریابی، رزرو مصاحبه و سرویس کارفرما اضافه شوند، اما این‌ها scope پیاده‌سازی فاز فعلی نیستند. اول باید landscape منابع و دادهٔ واقعی آن‌ها شناخته شود؛ بعد طرح دامنه، database و roadmap محصول تصویب شود.

متمم جاری docs/PROJECT_GOALS.md مورخ ۱۴ دسامبر ۲۰۲۶ بر بندهای قدیمی‌تر همان سند مقدم است: دیتاست قدیمی ۴۳ستونی JobVision و مسیر دانشجویی فعلاً اولویت/معیار طراحی نیست. شمار حدود ۷۸٬۶۵۶ آگهی فعلی عدد گزارش‌شده مدیر است، نه عددی که این مرحله لازم باشد دوباره جمع‌آوری یا تأیید کنی. داده موجود ارزشمند است و در فاز migration باید با backup و تطبیق حفظ شود؛ آن را حذف یا overwrite نکن.

پیش از کار این فایل‌ها را کامل بخوان:
- docs/PROJECT_GOALS.md و متمم جاری آن
- PROJECT_MEMORY.md
- docs/AGENT_RUNBOOK.md
- docs/ARCHITECTURE_AUDIT_PROPOSAL_FA.md
- docs/PLATFORM_AND_PHASE_ROADMAP_FA.md
- docs/SITES/README.md و همه پرونده‌های موجود در docs/SITES/

اگر سند قدیمی با این مأموریت تعارض داشت، تصمیم جدید مدیر و قواعد ایمنی این پرامپت مقدم‌اند؛ تعارض و محل دقیقش را در گزارش ثبت کن.

## گام 0 — اثبات محیط امن، بدون تغییر
این سرور میزبان سایت زنده در پورت 8050 است. ابتدا فقط با فرمان‌های read-only وضعیت git، مسیر repo، commit و مسیر واقعی process/container را شناسایی کن. حداقل ثبت کن:
- pwd, git status --short --branch, git branch --show-current, git rev-parse HEAD
- docker compose ps فقط برای مشاهده؛ اگر به دسترسی نیاز ندارد.
- مسیر کاری و نام سرویس‌هایی که از آن استفاده می‌کنند؛ هیچ env یا secret را چاپ نکن.

هیچ فایل/DB/config در دایرکتوری تولید (`/home/duna/iran-jobs-monitor`) تغییر نده. به کانتینرهای `jobs-dashboard` و `jobs-scheduler` دست نزن: stop/restart/build/recreate ممنوع. به پورت‌های 8050، 80/443، nginx، firewall و سرویس‌های دیگر دست نزن. هیچ crawl یا import/backfill را اجرا نکن.

checkout توسعه را در مسیر مجزایی مثل `/home/duna/iran-jobs-monitor-dev` و دقیقاً از branch `arena/c7ff8990-iran-jobs-monitor` بساز؛ قبل از استفاده، مسیر مقصد را بررسی کن. در checkout تولید checkout/pull/reset نکن. تفاوت commit branch با main را فقط گزارش کن؛ merge/rebase خودسرانه ممنوع.

تنها پس از audit فایل‌های compose و اثبات اینکه env/DB/volumes/network به production وصل نیستند، مجاز هستی stack مستقل توسعه را در همان مسیر dev با Compose project name یکتا بسازی. scheduler/crawler را اصلاً در dev بالا نیاور. هر سرویس وب آزمایشی فقط روی `127.0.0.1:8051` bind شود (نه `0.0.0.0`؛ پورت firewall باز نشود) و فقط اگر پیکربندی آن به DB آزمایشی مستقل یا حالت بدون DB محدود است. اگر برنامه به DB production وابسته است یا جداسازی قطعی نیست، آن را اجرا نکن؛ به‌جایش گزارش و پیشنهاد تغییر امن ارائه بده. هیچ volume موجود یا ناشناخته‌ای را حذف نکن.

تغییر اسنادی/توسعه‌ای را فقط در checkout ایزوله و همین branch انجام بده؛ branch را عوض نکن و به main push نکن. اگر شاخه یا checkout ایزوله در دسترس نیست، فقط گزارش read-only بساز و پیش از هر edit/ساخت stack متوقف شو.

## گام 1 — تحلیل منابع، تک‌به‌تک
منابع اولیه مدیر:
1) JobVision — jobvision.ir
2) Jobinja — jobinja.ir
3) IranTalent — irantalent.com
4) E-estekhdam — e-estekhdam.com
5) IranEstekhdam — iranestekhdam.ir
6) Quera Jobs — quera.org
7) Karboom — karboom.io
8) Divar — divar.ir
9) Sheypoor — sheypoor.com
10) Daneshkar — daneshkar.net

منابع تکمیلی برای کشف و اولویت‌بندی، نه فرضِ معتبر/فعال‌بودن: Kardix, Mirana, IranOilJob, Ireferr, Karpishe, Mellikar, Hamijobs, AriaJob، صفحه‌های Careers شرکت‌ها و سایر منابع استخدامی ایران.

برای هر منبع از ابتدا هویت دامنه و اینکه دقیقاً سرویس چه نوع داده‌ای دارد را تأیید کن؛ به نام برند/دامنه از prompt اکتفا نکن. داده را از سایر منابع کپی نکن. سایت بازارگاهی مثل Divar/Sheypoor را فقط در صورت وجود دسته/آگهی استخدام عمومی و شرایط مجاز بررسی کن.

### برای هر سایت شواهد زیر را جمع کن
A. هویت: نام برند/شرکت، canonical domain، زبان/کشور، URL صفحه اصلی و زمان بررسی.
B. سیاست: terms of service، robots.txt، privacy، policy/API docs، قواعد rate/access/use/storage، محدودیت سن/حساب/منطقه. URL و تاریخ و خلاصه دقیق بده. robots.txt را به‌تنهایی مجوز حقوقی فرض نکن.
C. Surface عمومی: صفحه listing، detail، company/profile، category، sitemap، JSON-LD schema.org/JobPosting، API مستند یا endpoint عمومیِ بدون احراز هویت. endpoint را فقط پس از مشاهده واقعی ثبت کن؛ نام حدسی نساز.
D. رفتار: pagination/cursor/page number، sort، filters، archive/history، update cadence، تشخیص حذف و repost، شناسه پایدار، URL canonical و نرخ/خطاهای قابل مشاهده.
E. داده: هر فیلد خام و محل دقیق آن (listing/detail/company/HTML/JSON-LD/API)، datatype، زبان، واحد، nullable/optional، نمونه مقدار sanitized، confidence و وضعیت پوشش.
   حداقل گروه‌ها: آگهی؛ شرکت؛ مکان؛ حقوق/واحد/دوره؛ نوع همکاری/work mode؛ seniority/experience؛ education؛ skills؛ category taxonomy؛ description/responsibilities/requirements/benefits؛ publication/activation/expiry/update dates؛ application link/status؛ source-specific fields و metadata.
F. سیاست جمع‌آوری پیشنهادی: discovery جدا از detail/company enrichment، حد درخواست پایین، per-domain budget، retry/backoff، checkpoint و توقف هنگام 403/429/CAPTCHA یا policy ambiguity. هیچ تکنیکی برای دور زدن محدودیت ارائه یا اجرا نکن.
G. تصمیم: Go / Conditional / No-go با دلیل، خطرها، هزینه و کیفیت احتمالی، fixture/test لازم، و اینکه آیا اصلاً سایت ارزش connector مستقل دارد.

### قاعده شواهد
هر گزاره باید یکی از این labelها را داشته باشد: [OBSERVED] مشاهده مستقیم با URL+زمان+روش؛ [DOC] مستند رسمی با URL+تاریخ؛ [REPO] فقط از کد/اسناد ریپو؛ [INFERRED] استنتاج که هنوز تأیید نشده؛ [UNKNOWN] نامعلوم.
برای [OBSERVED] یک نمونه کوچک sanitized یا شرح reproducible ثبت کن؛ اطلاعات تماس/شناسه کاربر/داده حساس را حذف کن. اگر سایتی قابل دسترسی نیست، login می‌خواهد، policy مبهم است یا دسترسی محدود شده، از آن عبور نکن؛ نتیجه UNKNOWN/No-go موقت ثبت کن.

## گام 2 — به‌روزرسانی اسناد
- docs/SITES/README.md را با وضعیت کلی، منبع‌ها، شواهد و اولویت‌ها به‌روز کن.
- برای هر یک از ۱۰ منبع اولیه یک پرونده docs/SITES/<slug>.md مستقل نگه دار.
- پرونده JobVision باید کد موجود را از شواهد زنده جدا کند؛ endpointهای PROJECT_MEMORY را [REPO] علامت بزن تا دوباره مشاهده شوند.
- ماتریس پوشش هر سایت: field, source path, raw key, normalized target candidate, type/unit/language, nullable, evidence, observed coverage (فقط اگر اندازه‌گیری شده), gaps, test fixture.
- پرونده منابع تکمیلی را به‌صورت candidate register بنویس؛ برای هر candidate وضعیت فعال‌بودن/اعتبار را حدس نزن.
- هیچ schema/migration یا مدل نهایی دیتابیس را هنوز طراحی و اجرا نکن. خروجی این فاز، نقشه واقعی داده‌هاست تا پس از آن ERD با دید چندسایتی طراحی شود.
- README/docs موجود را با ارجاع به این Phase 2 همسو کن، اما یادداشت تاریخی را پاک نکن؛ متمم/تاریخ و تصمیم مدیر را ثبت کن.

## گام 3 — اولویت‌بندی محصول/منابع
منابع را بر اساس شواهد رتبه‌بندی کن: legal/access feasibility, count/coverage signal (فقط منبع‌دار), field richness, company intelligence, update cadence, uniqueness vs overlap, engineering/maintenance cost, data quality, value for analytics/business. امتیازهای بدون داده را «نامعلوم» بگذار؛ عددسازی نکن.

## خروجی نهایی این دور
1. وضعیت git/workspace و تأیید اینکه production دست‌نخورده ماند.
2. فایل‌های جدید/تغییریافته.
3. خلاصه مستقل هر سایت: وضعیت evidence، عمومی‌ترین مسیر مجاز، حوزه‌های داده، محدودیت/ریسک و تصمیم موقت.
4. جدول اولویت منابع و توضیح شکاف شواهد.
5. فهرست سوال‌ها/تصمیم‌هایی که فقط مدیر می‌تواند بدهد.
6. محدودیت‌ها و گام پیشنهادی پس از تکمیل Phase 2: ارائه ERD/ADR و پیشنهاد DB برای تصویب، نه پیاده‌سازی خودسرانه.
7. `git diff --check` و هر تست مستندی که اجرا شده؛ تست فقط با fixture، نه crawl زنده.

بعد از گزارش Phase 2 متوقف شو. برای schema، migration، crawler changes، deploy، پورت، سرویس یا اتصال DB production منتظر تأیید صریح مدیر بمان.
```

---

## بخش C — قالب گزارش شروع از ایجنت

```text
Phase 2 status: IN PROGRESS / BLOCKED
Production changed: NO
Production services restarted: NO
Current server repo path (do not expose secrets):
Current branch + commit:
Isolated worktree path:
Sites with evidence completed:
Sites still unknown/blocked:
Documents updated:
Policy/access concerns requiring manager decision:
Next read-only research action:
```

---

## یادداشت درباره دادهٔ سرور

برای Phase 2 به DB زنده، credentials یا dump داده نیاز نیست. عدد ۷۸٬۶۵۶ را طبق گفته مدیر به‌عنوان مقدار گزارش‌شده ذکر کن، نه مقدار مستقل تأییدشده. وقتی نوبت migration رسید، مسئولیت جداگانه شامل backup، manifest، شمارش قبل/بعد، تطبیق کلیدها، hash/coverage و rollback تعریف خواهد شد. در آن زمان مجوز و روش امن دسترسی باید از مدیر گرفته شود.

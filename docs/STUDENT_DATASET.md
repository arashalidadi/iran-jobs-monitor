# دیتاست دانشجویی — نگاشت کامل ۴۳ ستون قدیمی به دیتابیس جدید

> نسخه ۲.۰ — ۲۰۲۶-۱۲-۲۴ (گام بعدی پروژه)
>
> منبع نام ستون‌ها: دیتاست رسمی HF [`JobVision/JobVision_Jobposts_Dataset`](https://huggingface.co/datasets/JobVision/JobVision_Jobposts_Dataset)
> (ساختار واقعی با API دیتاست‌سرور HF استخراج و تأیید شد — ۳۶۴٬۸۳۸ ردیف در نسخهٔ قدیمی).
>
> در دیتابیس جدید، **همهٔ ۴۳ ستون قدیمی** از دو جدول `job_posts` و `companies`
> + نمای `student_dataset_v1` قابل بازیابی‌اند؛ **بدون هیچ مشتق‌گیری/ترجمهٔ ماشینی**،
> چون برای هر ستون فارسی، معادل انگلیسی‌اش مستقیماً از خود API جاب‌ویژن می‌آید
> (titleFa / titleEn).

## نمای دانشجویی و خروجی

```bash
# داخل کانتینر:
python -m scripts.migrate_v2             # ساخت/به‌روزرسانی جدول companies + ستون‌ها + نمای ۴۳ ستونه
python -m scripts.export_student_dataset # خروجی CSV با utf-8-sig در data/export/
```

- نام نما: `student_dataset_v1` (داخل همان `data/jobs.db`)
- خواندن مستقیم SQL: `SELECT * FROM student_dataset_v1;`
- خروجی CSV: `data/export/student_dataset_v1_YYYYMMDD.csv`

## جدول نگاشت کامل — ۴۳ ستون

### ستون‌های اگهی (۲۹ ستون) — از جدول `job_posts`

| # | نام ستون قدیمی | چه چیزی را نشان می‌دهد | منبع در دیتابیس جدید |
|---|---|---|---|
| 1 | `RowNumber` | شمارهٔ ردیف (مرتب بر اساس جدیدترین اگهی) | تولیدشده در نما — `ROW_NUMBER() OVER (ORDER BY posted_at DESC)` |
| 2 | `Jobpost_RawTitle` | عنوان خام اگهی | `job_posts.title` |
| 3 | `Jobpost_PreferredGender` | جنسیت مطلوب اگهی (مثل «تفاوتی ندارد») | `job_posts.gender_fa` ← `gender.titleFa` |
| 4 | `Jobpost_ProvinceFa` | استان محل کار (فارسی) | `job_posts.province` ← `location.province.titleFa` |
| 5 | `Jobpost_ProvinceEn` | استان محل کار (انگلیسی) | `job_posts.province_en` ← `location.province.titleEn` |
| 6 | `Jobpost_WorkTypeFa` | نوع همکاری (فارسی — تمام‌وقت/پاره‌وقت/...) | `job_posts.job_type` ← `workType.titleFa` |
| 7 | `Jobpost_WorkTypeEn` | نوع همکاری (انگلیسی) | `job_posts.work_type_en` ← `workType.titleEn` |
| 8 | `Jobpost_SalaryCanBeShown` | آیا حقوق اعلام شده؟ (بولی) | `job_posts.salary_can_be_shown` ← وجود `salary` در پاسخ API |
| 9 | `Jobpost_MinSalary` | حداقل حقوق اعلام‌شده | `job_posts.salary_min` ← `salary.min` |
| 10 | `Jobpost_MaxSalary` | حداکثر حقوق اعلام‌شده | `job_posts.salary_max` ← `salary.max` |
| 11 | `Jobpost_MainJobCategory` | دستهٔ اصلی شغلی (فا) | `job_posts.main_category_fa` ← `jobCategories[0].titleFa` |
| 12 | `Jobpost_SecondaryJobCategories` | دسته‌های شغلی فرعی | `job_posts.secondary_categories_fa` ← `jobCategories[1:].titleFa` با «\|» جدا |
| 13 | `Jobpost_IndustryFa` | صنعت اگهی (فا — مثل «دارو») | `job_posts.industry_fa` ← `industry.titleFa` |
| 14 | `Jobpost_IndustryEn` | صنعت اگهی (ان) | `job_posts.industry_en` ← `industry.titleEn` |
| 15 | `Jobpost_RequiredExperienceYears` | سابقهٔ کار لازم (سال) | `job_posts.required_experience_years` ← `requiredRelatedExperienceYears` |
| 16 | `Jobpost_RequiredRelatedExperienceInThisIndustry` | سابقهٔ مرتبط لازم است؟ (بولی) | `job_posts.related_experience_industry` ← `requiredRelatedExperienceYears > 0` |
| 17 | `Jobpost_CompanyWorkTimesDescription` | توضیح ساعات/روزهای کاری | `job_posts.work_days` ← `workDays` |
| 18 | `Jobpost_LanguageSkills` | زبان‌های موردنیاز با سطح | `job_posts.language_skills` ← `languageRequirements[].language+level` با «\|» |
| 19 | `Jobpost_SoftwareSkills` | نرم‌افزارهای موردنیاز با سطح | `job_posts.software_skills` ← `softwareRequirements[].software+skill` با «\|» |
| 20 | `Jobpost_AcademicFields` | رشته‌های تحصیلی با مقطع | `job_posts.academic_fields` ← `academicRequirements[].academicField+degreeLevel` با «\|» |
| 21 | `Jobpost_BenefitFa` | مزایای اگهی (فا) | `job_posts.benefits_fa` ← `benefits[].titleFa` با «\|» |
| 22 | `Jobpost_BenefitEn` | مزایای اگهی (ان) | `job_posts.benefits_en` ← `benefits[].titleEn` با «\|» |
| 23 | `Jobpost_HasDisabilitySupport` | مناسب افراد دارای معلولیت؟ (بولی) | `job_posts.disability_support` ← `suitableForDisabled` |
| 24 | `Jobpost_RequiredMinAge` | حداقل سن | `job_posts.min_age` ← `requiredAgeMin` |
| 25 | `Jobpost_RequiredMaxAge` | حداکثر سن | `job_posts.max_age` ← `requiredAgeMax` |
| 26 | `Jobpost_RequiredMilitaryServiceCard` | کارت پایان خدمت لازم؟ (بولی) | `job_posts.military_service` ← `shouldDoneMilitaryService` |
| 27 | `Jobpost_IsRemote` | دورکاری؟ (بولی) | `job_posts.is_remote` ← `isRemote` |
| 28 | `Jobpost_IsInternship` | کارآموزی؟ (بولی) | `job_posts.is_internship` ← `isInternship` |
| 29 | `Jobpost_PriorityWithLocalCandidate` | اولویت با متقاضی بومی؟ (بولی) | `job_posts.priority_local` ← `priorityWithLocalCandidate` |
| 30 | `Jobpost_ActivationTime_YEAR_MONTH` | ماه فعال‌شدن اگهی (YYYY-MM) | `strftime('%Y-%m', job_posts.posted_at)` ← `activationTime.date` |

### ستون‌های شرکت (۱۳ ستون) — از جدول `companies` با پیوند `job_posts.company_id`

| # | نام ستون قدیمی | چه چیزی را نشان می‌دهد | منبع در دیتابیس جدید |
|---|---|---|---|
| 31 | `Company_AgeFromEstablishmentYear` | عمر شرکت از سال تأسیس (سال شمسی جاری − `establishmentYear`) | محاسبه در نما از `companies.establishment_year` |
| 32 | `Company_ProvinceFa` | استان شرکت (فا) | `companies.province_fa` ← API شرکت |
| 33 | `Company_ProvinceEn` | استان شرکت (ان) | `companies.province_en` ← API شرکت |
| 34 | `Company_CityFa` | شهر شرکت (فا) | `companies.city_fa` ← API شرکت |
| 35 | `Company_CityEn` | شهر شرکت (ان) | `companies.city_en` ← API شرکت |
| 36 | `Comany_CompanyOwnershipTypesFa` | نوع مالکیت شرکت (فا) — **تایپوی «Comany» عمداً حفظ شده** | `companies.ownership_fa` ← `companyOwnership.titleFa` |
| 37 | `Company_CompanyOwnershipTypesEn` | نوع مالکیت شرکت (ان) | `companies.ownership_en` ← `companyOwnership.titleEn` |
| 38 | `Company_SizeFa` | اندازهٔ شرکت (فا — مثل «1001 تا 5000 نفر») | `companies.size_fa` ← `companySize.titleFa` |
| 39 | `Company_SizeEn` | اندازهٔ شرکت (ان) | `companies.size_en` ← `companySize.titleEn` |
| 40 | `Company_ActivityTypeFa` | نوع فعالیت شرکت (فا) | `companies.activity_type_fa` ← `companyType.titleFa` |
| 41 | `Company_ActivityTypeEn` | نوع فعالیت شرکت (ان) | `companies.activity_type_en` ← `companyType.titleEn` |
| 42 | `Company_IndustryFa` | صنعت اصلی شرکت (فا) | `companies.industry_fa` ← `industries[0].titleFa` |
| 43 | `Company_IndustryEn` | صنعت اصلی شرکت (ان) | `companies.industry_en` ← `industries[0].titleEn` |

> نکتهٔ شمارهٔ ۳۶: نام ستون در دیتاست قدیمی `Comany_CompanyOwnershipTypesFa`
> است (بدون p) — چون خواستهٔ پروژه «دقیقاً همان ۴۳ نام ستونی قدیمی» است، همین
> نوشتار تاریخی در نما حفظ شده است.

## ستون‌های اضافه‌ای که دیتاست قدیمی نداشت (بونوس دیتابیس جدید)

### روی اگهی‌ها (`job_posts`)

| ستون | معنی |
|---|---|
| `skills` (JSON) | مهارت‌های کلیدی اگهی |
| `description` | متن کامل توضیحات اگهی (بدون HTML) |
| `salary_text` | متن حقوق (مثل «از ۲۰ تا ۳۵ میلیون تومان») |
| `deadline` | مهلت درخواست (`expireTime.date`) |
| `posted_at` / `first_seen_at` / `last_seen_at` | تاریخ‌های زمانی دقیق |
| `work_mode` | حضوری/دورکار/ترکیبی |
| `experience_level` | سطح تجربه (`seniorityLevel` — کارشناس/...) |
| `is_active` / `is_urgent` (در raw_json) | وضعیت اگهی |
| `source_id` | شناسهٔ اصلی اگهی در جاب‌ویژن |
| `url` | لینک مستقیم اگهی |
| `raw_json` | پاسخ کامل خام API — هیچ داده‌ای گم نمی‌شود |

### روی شرکت‌ها (`companies`)

| ستون | معنی |
|---|---|
| `company_id` | شناسهٔ شرکت در جاب‌ویژن (پیوند اگهی↔شرکت) |
| `brand_fa` / `brand_en` | برند شرکت |
| `short_description_fa/en` | توضیح کوتاه |
| `description_fa/en` | معرفی کامل شرکت |
| `products_services_fa/en` | محصولات/خدمات |
| `website_address` | وب‌سایت رسمی |
| `industries_json` | همهٔ صنایع شرکت |
| `benefits_json` | مزایای اعلام‌شدهٔ شرکت |
| `logo_url` / `header_image_url` | تصاویر |
| `is_governmental` | دولتی بودن |
| `active_job_post_count` / `job_post_count` | تعداد اگهی فعال/تاریخی |
| `interview_feedback_count` | تعداد بازخورد مصاحبه |
| `score_total` / `scores_json` | امتیاز کل و ۱۲ امتیاز تفکیکی (فرهنگ، حقوق، مدیریت و ...) |
| `raw_json` | پاسخ کامل خام API شرکت |
| `scraped_at` / `updated_at` | زمان‌های اسکرپ/به‌روزرسانی |

## دو منبع دادهٔ شرکت‌ها

1. **دادهٔ جاسازی‌شده در هر اگهی** (بدون درخواست اضافه): شیء `company` داخل پاسخ
   `JobPost/Detail` — شامل نام Fa/En، برند، توضیحات، محصولات، سال تأسیس، وب‌سایت،
   اندازه، مالکیت، نوع فعالیت، صنایع، امتیازها. از این به بعد با ذخیرهٔ هر اگهی
   جدید، خودکار در `companies` ثبت می‌شود (`app/company_service.py`).
2. **API اختصاصی شرکت** (`Company/Details?companyId=`): به‌علاوهٔ موارد بالا،
   استان/شهرِ شرکت و آمار را هم می‌دهد؛ توسط `scripts/scrape_companies.py`
   به‌صورت پس‌زمینه و محترمانه (تأخیر ۱.۲ ثانیه) برای همهٔ شرکت‌ها گرفته می‌شود.

## نکات سازگاری با دیتاست قدیمی

- ستون‌های بولی در نما به‌صورت 0/1 هستند؛ در خروجی CSV به True/False تبدیل می‌شوند (مثل HF).
- `RowNumber` در نسخهٔ قدیمی روی ۳۶۴٬۸۳۸ اگهی بود؛ در نسخهٔ جدید روی اگهی‌های
  فعلی دیتابیس (مرتب بر اساس جدیدترین).
- `Company_AgeFromEstablishmentYear` در دیتاست قدیمی از نوع رشته بود؛ نما هم
  رشته برمی‌گرداند (مثل «31») تا رفتار یکسان بماند.
- ستون‌های چندمقداری (زبان‌ها/نرم‌افزارها/رشته‌ها/مزایا) با «\|» جدا می‌شوند.
- اگهی‌هایی که هنوز جزئیات کاملشان پر نشده، در ستون‌های مفقودی NULL دارند؛
  بک‌فیل‌های `fill_details` و `extract_fields` به‌تدریج این NULLها را پر می‌کنند.

### دو ستون با منبع خاص (شفاف‌سازی کامل)

- **`Jobpost_RequiredExperienceYears`**: در پاسخ `JobPost/Detail` این فیلد همیشه
  null است؛ مقدار واقعی (سال سابقهٔ لازم، مثل 0/2/5) در `properties` لیست
  اگهی‌های هر شرکت (`GetListOfCompanyJobPosts`) قرار دارد. به همین دلیل
  `scripts/scrape_companies.py` همراه هر شرکت، این مقدار را روی اگهی‌های مرتبط
  همان شرکت می‌نشاند (fill-if-empty). تا اتمام بک‌فیل شرکت‌ها، بخشی از ردیف‌ها
  در این ستون NULL دارند.
- **`Jobpost_PriorityWithLocalCandidate`**: هیچ‌کدام از APIهای فعلی که استفاده
  می‌کنیم (Detail/Company Details/List) این فیلد را برنمی‌گردانند. ستون در
  دیتابیس نگه داشته شده و اگر API در آینده آن را برگرداند خودکار پر می‌شود؛
  در نما پیش‌فرض False (0) است.

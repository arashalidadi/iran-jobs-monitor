"""خروجی CSV دیتاست دانشجویی از نمای student_dataset_v1 — دقیقاً ۴۳ ستون قدیمی.

استفاده:
    python -m scripts.export_student_dataset
    python -m scripts.export_student_dataset --out data/export/student_v1.csv

- فایل CSV با utf-8-sig ذخیره می‌شود تا در اکسل هم فارسی درست باز شود.
- ستون‌های بولی مثل دیتاست قدیمی به True/False متنی تبدیل می‌شوند.
- خروجی در data/export/ (کنار jobs.db) ساخته می‌شود.
"""
import argparse
import csv
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from config import DATABASE_URL

BOOL_COLUMNS = {
    "Jobpost_SalaryCanBeShown",
    "Jobpost_RequiredRelatedExperienceInThisIndustry",
    "Jobpost_HasDisabilitySupport",
    "Jobpost_RequiredMilitaryServiceCard",
    "Jobpost_IsRemote",
    "Jobpost_IsInternship",
    "Jobpost_PriorityWithLocalCandidate",
}
CHUNK = 5000


def main():
    ap = argparse.ArgumentParser(description="خروجی CSV دیتاست دانشجویی (۴۳ ستون قدیمی)")
    ap.add_argument("--out", default=None, help="مسیر فایل خروجی CSV")
    args = ap.parse_args()

    db_path = DATABASE_URL.split("sqlite:///")[-1]
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    try:
        cur.execute("SELECT * FROM student_dataset_v1")
    except sqlite3.OperationalError as exc:
        raise SystemExit(
            f"نمای student_dataset_v1 یافت نشد ({exc}) — اول اجرا کنید: python -m scripts.migrate_v2"
        )

    cols = [d[0] for d in cur.description]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    out_path = Path(args.out or f"data/export/student_dataset_v1_{stamp}.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    n = 0
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        while True:
            rows = cur.fetchmany(CHUNK)
            if not rows:
                break
            for r in rows:
                vals = []
                for c in cols:
                    v = r[c]
                    if c in BOOL_COLUMNS and v is not None:
                        v = bool(v)
                    vals.append(v)
                w.writerow(vals)
                n += 1
            print(f"\r{n} ردیف نوشته شد...", end="", flush=True)
    conn.close()

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"\nخروجی آماده شد: {out_path} | {n} ردیف | {len(cols)} ستون | {size_mb:.1f} MB")


if __name__ == "__main__":
    main()

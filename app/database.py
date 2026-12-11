"""اتصال دیتابیس (SQLAlchemy 2.0) — پیش‌فرض SQLite با حالت WAL."""
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config import DATABASE_URL

if DATABASE_URL.startswith("sqlite"):
    _path = DATABASE_URL.split("sqlite:///")[-1]
    Path(_path).parent.mkdir(parents=True, exist_ok=True)
    # timeout=30: نویسندهٔ دوم به‌جای خطای فوری «database is locked» تا ۳۰ ثانیه صبر می‌کند.
    # (دو اسکریپت هم‌زمان — مثل fill_details در حال چرخش + اجرای زمان‌بندی‌شده — قبلاً
    #  کل اجرا را با OperationalError ساقط می‌کردند.)
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False, "timeout": 30})

    @event.listens_for(engine, "connect")
    def _sqlite_pragma(dbapi_conn, _record):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA busy_timeout=30000")
        cur.close()
else:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def init_db():
    from app import models  # noqa: F401  (ثبت مدل‌ها روی Base)

    Base.metadata.create_all(engine)


def get_session():
    return SessionLocal()

"""ایجاد جداول دیتابیس."""
import logging

from app.database import init_db

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    init_db()
    print("دیتابیس و جداول ساخته شد.")

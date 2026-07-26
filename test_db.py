# test_db.py
# Проверка подключения к базе данных

import psycopg2
from config import DB_CONFIG

try:
    conn = psycopg2.connect(**DB_CONFIG)
    print("✅ Подключение к БД успешно!")
    conn.close()
except Exception as e:
    print(f"❌ Ошибка: {e}")

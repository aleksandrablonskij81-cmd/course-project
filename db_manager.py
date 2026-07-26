# db_manager.py
# Класс для работы с базой данных

import psycopg2
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DBManager:
    """Класс для работы с PostgreSQL базой данных."""

    def __init__(self, db_config):
        self.db_config = db_config
        self.connection = None
        self.cursor = None

    def connect(self):
        """Устанавливает соединение с базой данных."""
        try:
            self.connection = psycopg2.connect(**self.db_config)
            self.cursor = self.connection.cursor()
            logger.info("Подключение к БД установлено")
        except Exception as e:
            logger.error(f"Ошибка подключения к БД: {e}")
            raise

    def disconnect(self):
        """Закрывает соединение с базой данных."""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            logger.info("Подключение к БД закрыто")

    def create_tables(self):
        """Создает таблицы countries и aeroplanes."""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS countries (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) UNIQUE NOT NULL,
                    latitude FLOAT,
                    longitude FLOAT
                );
            """)

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS aeroplanes (
                    id SERIAL PRIMARY KEY,
                    icao24 VARCHAR(10) NOT NULL,
                    callsign VARCHAR(20),
                    country_id INTEGER REFERENCES countries(id),
                    latitude FLOAT,
                    longitude FLOAT,
                    velocity FLOAT,
                    last_seen TIMESTAMP
                );
            """)

            self.connection.commit()
            logger.info("Таблицы созданы успешно")
        except Exception as e:
            logger.error(f"Ошибка создания таблиц: {e}")
            self.connection.rollback()
            raise

    def insert_countries(self, countries_data):
        """Загружает данные о странах в таблицу."""
        try:
            for name, (lat, lon) in countries_data.items():
                self.cursor.execute("""
                    INSERT INTO countries (name, latitude, longitude)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (name) DO NOTHING;
                """, (name, lat, lon))

            self.connection.commit()
            logger.info(f"Загружено {len(countries_data)} стран")
        except Exception as e:
            logger.error(f"Ошибка загрузки стран: {e}")
            self.connection.rollback()
            raise

    def insert_aeroplanes(self, aeroplanes_data):
        """Загружает данные о самолетах в таблицу."""
        if not aeroplanes_data:
            logger.warning("Нет данных для загрузки")
            return

        try:
            self.cursor.execute("SELECT id, name FROM countries;")
            country_map = {name: id_ for id_, name in self.cursor.fetchall()}

            count = 0
            for plane in aeroplanes_data:
                country_id = country_map.get(plane[2])
                last_seen = None
                if plane[4]:
                    last_seen = datetime.fromtimestamp(int(plane[4]))

                self.cursor.execute("""
                    INSERT INTO aeroplanes 
                    (icao24, callsign, country_id, latitude, longitude, velocity, last_seen)
                    VALUES (%s, %s, %s, %s, %s, %s, %s);
                """, (plane[0], plane[1], country_id, plane[6], plane[5], plane[9], last_seen))
                count += 1

            self.connection.commit()
            logger.info(f"Загружено {count} самолетов")
        except Exception as e:
            logger.error(f"Ошибка загрузки самолетов: {e}")
            self.connection.rollback()
            raise

    # ========== МЕТОДЫ ДЛЯ АНАЛИЗА ==========

    def get_countries_and_aeroplanes_count(self):
        """Возвращает список стран и количество самолетов."""
        try:
            self.cursor.execute("""
                SELECT c.name, COUNT(a.id) as count
                FROM countries c
                LEFT JOIN aeroplanes a ON c.id = a.country_id
                GROUP BY c.id, c.name
                ORDER BY count DESC;
            """)
            return self.cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка запроса: {e}")
            return []

    def get_all_aeroplanes(self):
        """Возвращает список всех воздушных судов."""
        try:
            self.cursor.execute("""
                SELECT a.*, c.name as country_name
                FROM aeroplanes a
                LEFT JOIN countries c ON a.country_id = c.id;
            """)
            return self.cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка запроса: {e}")
            return []

    def get_avg_speed(self):
        """Возвращает среднюю скорость самолетов."""
        try:
            self.cursor.execute("""
                SELECT AVG(velocity) 
                FROM aeroplanes 
                WHERE velocity IS NOT NULL;
            """)
            result = self.cursor.fetchone()[0]
            return result if result else 0.0
        except Exception as e:
            logger.error(f"Ошибка запроса: {e}")
            return 0.0

    def get_aeroplanes_with_higher_speed(self):
        """Возвращает самолеты со скоростью выше средней."""
        avg_speed = self.get_avg_speed()
        if avg_speed == 0:
            return []

        try:
            self.cursor.execute("""
                SELECT a.*, c.name as country_name
                FROM aeroplanes a
                LEFT JOIN countries c ON a.country_id = c.id
                WHERE a.velocity > %s
                ORDER BY a.velocity DESC;
            """, (avg_speed,))
            return self.cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка запроса: {e}")
            return []

    def get_aeroplanes_with_keyword(self, keyword):
        """Возвращает самолеты с ключевым словом в позывном."""
        try:
            self.cursor.execute("""
                SELECT a.*, c.name as country_name
                FROM aeroplanes a
                LEFT JOIN countries c ON a.country_id = c.id
                WHERE LOWER(a.callsign) LIKE LOWER(%s);
            """, (f'%{keyword}%',))
            return self.cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка запроса: {e}")
            return []
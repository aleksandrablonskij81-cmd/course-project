# main.py
import time
import logging
from config import DB_CONFIG, COUNTRIES
from api_client import get_country_coordinates, fetch_aircraft_data
from db_manager import DBManager


def main():
    print("=" * 60)
    print("🚀 ЗАПУСК КУРСОВОЙ РАБОТЫ")
    print("=" * 60)
    print()

    print("📌 Шаг 1: Создание менеджера БД...")
    db_manager = DBManager(DB_CONFIG)
    print("   ✅ Менеджер БД создан")

    try:
        print("\n📌 Шаг 2: Подключение к базе данных...")
        db_manager.connect()
        print("   ✅ Подключение к БД установлено")

        print("\n📌 Шаг 3: Создание таблиц...")
        db_manager.create_tables()
        print("   ✅ Таблицы созданы")

        print("\n📌 Шаг 4: Получение координат стран...")
        countries_data = {}
        for country in COUNTRIES:
            print(f"   ⏳ Получение координат для {country}...")
            coords = get_country_coordinates(country)
            if coords:
                countries_data[country] = coords
                print(f"   ✅ {country}: {coords}")
            else:
                print(f"   ❌ {country}: не найдена")
            time.sleep(1)

        if countries_data:
            print(f"\n📌 Шаг 5: Загрузка {len(countries_data)} стран в БД...")
            db_manager.insert_countries(countries_data)
            print("   ✅ Страны загружены")
        else:
            print("\n   ⚠️ Нет данных о странах")

        print("\n📌 Шаг 6: Получение данных о самолетах...")
        print("   ⏳ Запрос к OpenSky API (может занять 5-10 секунд)...")
        aircraft_data = fetch_aircraft_data()
        if aircraft_data:
            print(f"   ✅ Получено {len(aircraft_data)} самолетов")
            print("\n📌 Шаг 7: Загрузка самолетов в БД...")
            db_manager.insert_aeroplanes(aircraft_data)
            print("   ✅ Самолеты загружены")
        else:
            print("   ⚠️ Нет данных о самолетах")

        print("\n" + "=" * 60)
        print("📊 РЕЗУЛЬТАТЫ РАБОТЫ")
        print("=" * 60)

        print("\n📌 Страны и количество самолетов:")
        countries_count = db_manager.get_countries_and_aeroplanes_count()
        for country, count in countries_count:
            print(f"   {country}: {count} самолетов")

        all_planes = db_manager.get_all_aeroplanes()
        print(f"\n📌 Всего самолетов в БД: {len(all_planes)}")

        avg_speed = db_manager.get_avg_speed()
        print(f"\n📌 Средняя скорость: {avg_speed:.2f} м/с")

        high_speed = db_manager.get_aeroplanes_with_higher_speed()
        print(f"\n📌 Самолетов со скоростью выше средней: {len(high_speed)}")
        for plane in high_speed[:5]:
            print(f"   - Позывной: {plane[2]}, Скорость: {plane[6]:.2f} м/с")

        keyword = "ACA"
        keyword_planes = db_manager.get_aeroplanes_with_keyword(keyword)
        print(f"\n📌 Самолетов с позывным, содержащим '{keyword}': {len(keyword_planes)}")
        for plane in keyword_planes[:5]:
            print(f"   - Позывной: {plane[2]}")

        print("\n" + "=" * 60)
        print("✅ ПРОГРАММА УСПЕШНО ЗАВЕРШЕНА!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db_manager.disconnect()
        print("\n🔌 Подключение к БД закрыто")


if __name__ == "__main__":
    main()
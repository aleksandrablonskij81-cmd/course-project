# api_client.py
# Модуль для работы с API

import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_country_coordinates(country_name):
    """Получает координаты страны через Nominatim API."""
    try:
        params = {
            'q': country_name,
            'format': 'json',
            'limit': 1
        }
        headers = {'User-Agent': 'CourseworkApp/1.0'}

        response = requests.get(
            'https://nominatim.openstreetmap.org/search',
            params=params,
            headers=headers,
            timeout=10
        )
        response.raise_for_status()

        data = response.json()
        if data:
            lat = float(data[0]['lat'])
            lon = float(data[0]['lon'])
            logger.info(f"Координаты {country_name}: lat={lat}, lon={lon}")
            return (lat, lon)
        else:
            logger.warning(f"Страна {country_name} не найдена")
            return None

    except Exception as e:
        logger.error(f"Ошибка получения координат {country_name}: {e}")
        return None


def fetch_aircraft_data():
    """Получает данные о самолетах из OpenSky API."""
    try:
        response = requests.get(
            'https://opensky-network.org/api/states/all',
            timeout=15
        )
        response.raise_for_status()

        data = response.json()
        states = data.get('states', [])

        logger.info(f"Получены данные о {len(states)} самолетах")
        return states

    except Exception as e:
        logger.error(f"Ошибка получения данных о самолетах: {e}")
        return None

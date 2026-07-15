"""
OpenF1 API Client Module
"""

import requests
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)
BASE_URL = "https://api.openf1.org/v1"

def fetch_years() -> List[int]:
    """Fetch all available years from OpenF1 API."""
    try:
        response = requests.get(f"{BASE_URL}/meetings")
        response.raise_for_status()
        meetings = response.json()
        years = sorted(set(m.get('year') for m in meetings if m.get('year')))
        logger.info(f"Fetched {len(years)} years")
        return years
    except requests.RequestException as e:
        logger.error(f"Error fetching years: {e}")
        return []

def fetch_meetings(year: int) -> List[Dict]:
    """Fetch all races (meetings) for a given year."""
    try:
        params = {'year': year}
        response = requests.get(f"{BASE_URL}/meetings", params=params)
        response.raise_for_status()
        meetings = response.json()
        logger.info(f"Fetched {len(meetings)} meetings for year {year}")
        return meetings
    except requests.RequestException as e:
        logger.error(f"Error fetching meetings: {e}")
        return []

def fetch_sessions(meeting_key: str) -> List[Dict]:
    """Fetch all sessions for a given meeting."""
    try:
        params = {'meeting_key': meeting_key}
        response = requests.get(f"{BASE_URL}/sessions", params=params)
        response.raise_for_status()
        sessions = response.json()
        logger.info(f"Fetched {len(sessions)} sessions")
        return sessions
    except requests.RequestException as e:
        logger.error(f"Error fetching sessions: {e}")
        return []

def fetch_drivers(session_key: str) -> List[Dict]:
    """Fetch all drivers in a given session."""
    try:
        params = {'session_key': session_key}
        response = requests.get(f"{BASE_URL}/drivers", params=params)
        response.raise_for_status()
        drivers = response.json()
        logger.info(f"Fetched {len(drivers)} drivers")
        return drivers
    except requests.RequestException as e:
        logger.error(f"Error fetching drivers: {e}")
        return []

def fetch_telemetry(session_key: str, driver_number: int, lap_number: int) -> Dict:
    """Fetch telemetry data for a specific driver and lap."""
    try:
        telemetry_params = {
            'session_key': session_key,
            'driver_number': driver_number,
            'lap_number': lap_number
        }
        telemetry_response = requests.get(f"{BASE_URL}/telemetry", params=telemetry_params)
        telemetry_response.raise_for_status()
        telemetry_data = telemetry_response.json()

        car_data_params = {
            'session_key': session_key,
            'driver_number': driver_number,
            'lap_number': lap_number
        }
        car_data_response = requests.get(f"{BASE_URL}/car_data", params=car_data_params)
        car_data_response.raise_for_status()
        car_data = car_data_response.json()

        result = {
            'time': [],
            'speed': [],
            'rpm': [],
            'throttle': [],
            'brake': [],
            'gear': [],
            'distance': []
        }

        for point in telemetry_data:
            if point.get('time') is not None:
                result['time'].append(point.get('time'))
            if point.get('speed') is not None:
                result['speed'].append(point.get('speed'))
            if point.get('distance') is not None:
                result['distance'].append(point.get('distance'))

        for point in car_data:
            if point.get('time') is not None and point.get('time') in result['time']:
                idx = result['time'].index(point.get('time'))
                if idx < len(result['throttle']):
                    result['throttle'][idx] = point.get('throttle')
                    result['brake'][idx] = point.get('brake')
                    result['gear'][idx] = point.get('gear')
                    result['rpm'][idx] = point.get('rpm')
            elif point.get('time') is not None:
                result['time'].append(point.get('time'))
                result['throttle'].append(point.get('throttle'))
                result['brake'].append(point.get('brake'))
                result['gear'].append(point.get('gear'))
                result['rpm'].append(point.get('rpm'))
                result['speed'].append(None)
                result['distance'].append(None)

        logger.info(f"Fetched {len(result['time'])} telemetry points")
        return result
    except requests.RequestException as e:
        logger.error(f"Error fetching telemetry: {e}")
        return {}

def verify_api() -> bool:
    """Verify that the OpenF1 API is accessible."""
    try:
        response = requests.get(f"{BASE_URL}/meetings", timeout=5)
        response.raise_for_status()
        return True
    except requests.RequestException as e:
        logger.error(f"OpenF1 API is not accessible: {e}")
        return False

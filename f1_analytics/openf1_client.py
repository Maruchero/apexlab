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

def fetch_session_details(session_key: str) -> Dict:
    """Fetch details for a specific session by key."""
    try:
        params = {'session_key': session_key}
        response = requests.get(f"{BASE_URL}/sessions", params=params)
        response.raise_for_status()
        sessions = response.json()
        if sessions:
            logger.info(f"Fetched details for session {session_key}")
            return sessions[0]
        return {}
    except requests.RequestException as e:
        logger.error(f"Error fetching session details: {e}")
        return {}

def fetch_meeting_details(meeting_key: str) -> Dict:
    """Fetch details for a specific meeting by key."""
    try:
        params = {'meeting_key': meeting_key}
        response = requests.get(f"{BASE_URL}/meetings", params=params)
        response.raise_for_status()
        meetings = response.json()
        if meetings:
            logger.info(f"Fetched details for meeting {meeting_key}")
            return meetings[0]
        return {}
    except requests.RequestException as e:
        logger.error(f"Error fetching meeting details: {e}")
        return {}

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

def fetch_laps(session_key: str, driver_number: int) -> List[Dict]:
    """Fetch all laps for a driver in a session."""
    try:
        params = {'session_key': session_key, 'driver_number': driver_number}
        response = requests.get(f"{BASE_URL}/laps", params=params)
        response.raise_for_status()
        laps = response.json()
        logger.info(f"Fetched {len(laps)} laps for driver {driver_number}")
        return laps
    except requests.RequestException as e:
        logger.error(f"Error fetching laps: {e}")
        return []

def fetch_telemetry(session_key: str, driver_number: int, lap_number: int) -> Dict:
    """Fetch lap data and car telemetry for a specific driver and lap.

    1. Fetches the lap info from /laps (sector times, speeds, duration).
    2. Uses the lap's date_start and lap_duration to build a time window.
    3. Fetches /car_data filtered to that time window for detailed telemetry.
    """
    try:
        # --- Step 1: Fetch lap data ---
        lap_params = {
            'session_key': session_key,
            'driver_number': driver_number,
            'lap_number': lap_number,
        }
        lap_response = requests.get(f"{BASE_URL}/laps", params=lap_params)
        lap_response.raise_for_status()
        laps = lap_response.json()

        if not laps:
            logger.warning(
                f"No lap data for driver {driver_number}, "
                f"lap {lap_number}, session {session_key}"
            )
            return {}

        lap = laps[0]

        lap_info = {
            'date_start': lap.get('date_start'),
            'lap_duration': lap.get('lap_duration'),
            'duration_sector_1': lap.get('duration_sector_1'),
            'duration_sector_2': lap.get('duration_sector_2'),
            'duration_sector_3': lap.get('duration_sector_3'),
            'i1_speed': lap.get('i1_speed'),
            'i2_speed': lap.get('i2_speed'),
            'st_speed': lap.get('st_speed'),
            'is_pit_out_lap': lap.get('is_pit_out_lap'),
            'segments_sector_1': lap.get('segments_sector_1'),
            'segments_sector_2': lap.get('segments_sector_2'),
            'segments_sector_3': lap.get('segments_sector_3'),
        }

        # --- Step 2: Fetch car_data within the lap time window ---
        date_start = lap.get('date_start')
        lap_duration = lap.get('lap_duration')

        car_data = []
        if date_start:
            # Build URL manually because requests encodes >= / <= in
            # param keys, but the OpenF1 API needs them as literals.
            url = (
                f"{BASE_URL}/car_data"
                f"?session_key={session_key}"
                f"&driver_number={driver_number}"
                f"&date>={date_start}"
            )
            # If we know the lap duration, compute an upper bound so we
            # don't pull data from subsequent laps.
            if lap_duration is not None:
                from datetime import datetime, timedelta, timezone
                dt_start = datetime.fromisoformat(date_start)
                dt_end = dt_start + timedelta(seconds=lap_duration)
                url += f"&date<={dt_end.isoformat()}"

            car_data_response = requests.get(url)
            car_data_response.raise_for_status()
            car_data = car_data_response.json()

        # --- Step 3: Build result dict ---
        result = {
            'lap': lap_info,
            'date': [],
            'speed': [],
            'rpm': [],
            'throttle': [],
            'brake': [],
            'gear': [],
            'drs': [],
        }

        for point in car_data:
            result['date'].append(point.get('date'))
            result['speed'].append(point.get('speed'))
            result['rpm'].append(point.get('rpm'))
            result['throttle'].append(point.get('throttle'))
            result['brake'].append(point.get('brake'))
            result['gear'].append(point.get('n_gear'))
            result['drs'].append(point.get('drs'))

        logger.info(
            f"Fetched lap info + {len(result['date'])} car_data points "
            f"for driver {driver_number}, lap {lap_number}"
        )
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

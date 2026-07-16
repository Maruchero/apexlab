"""
OpenF1 API Client Module
"""

import requests
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)
BASE_URL = "https://api.openf1.org/v1"


def _get(endpoint: str, params: Optional[dict] = None) -> List[Dict]:
    """Helper method to make GET requests to the OpenF1 API."""
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", params=params)
        response.raise_for_status()
        data = response.json()
        logger.info(f"Successfully fetched {endpoint} (params: {params})")
        return data
    except requests.RequestException as e:
        logger.error(f"Error fetching {endpoint}: {e}")
        return []


def fetch_years() -> List[int]:
    """Fetch all available years from OpenF1 API."""
    meetings = _get("meetings")
    years = sorted(set(m.get("year") for m in meetings if m.get("year")))
    logger.info(f"Fetched {len(years)} years")
    return years


def fetch_meetings(year: int) -> List[Dict]:
    """Fetch all races (meetings) for a given year."""
    return _get("meetings", {"year": year})


def fetch_sessions(meeting_key: str) -> List[Dict]:
    """Fetch all sessions for a given meeting."""
    return _get("sessions", {"meeting_key": meeting_key})


def fetch_session_details(session_key: str) -> Dict:
    """Fetch details for a specific session by key."""
    sessions = _get("sessions", {"session_key": session_key})
    return sessions[0] if sessions else {}


def fetch_meeting_details(meeting_key: str) -> Dict:
    """Fetch details for a specific meeting by key."""
    meetings = _get("meetings", {"meeting_key": meeting_key})
    return meetings[0] if meetings else {}


def fetch_drivers(session_key: str) -> List[Dict]:
    """Fetch all drivers in a given session."""
    return _get("drivers", {"session_key": session_key})


def fetch_laps(session_key: str, driver_number: int) -> List[Dict]:
    """Fetch all laps for a driver in a session."""
    return _get("laps", {"session_key": session_key, "driver_number": driver_number})


def fetch_telemetry(session_key: str, driver_number: int, lap_number: int) -> Dict:
    """Fetch lap data and car telemetry for a specific driver and lap.

    1. Fetches the lap info from /laps (sector times, speeds, duration).
    2. Uses the lap's date_start and lap_duration to build a time window.
    3. Fetches /car_data filtered to that time window for detailed telemetry.
    """
    try:
        # --- Step 1: Fetch lap data ---
        lap_params = {
            "session_key": session_key,
            "driver_number": driver_number,
            "lap_number": lap_number,
        }
        laps = _get("laps", lap_params)

        if not laps:
            logger.warning(
                f"No lap data for driver {driver_number}, "
                f"lap {lap_number}, session {session_key}"
            )
            return {}


        # --- Step 2: Fetch car_data within the lap time window ---
        lap = laps[0]
        date_start = lap.get("date_start")
        lap_duration = lap.get("lap_duration")

        car_data = []
        if date_start:
            endpoint = (
                f"car_data"
                f"?session_key={session_key}"
                f"&driver_number={driver_number}"
                f"&date>={date_start}"
            )
            if lap_duration is not None:
                from datetime import datetime, timedelta

                dt_start = datetime.fromisoformat(date_start)
                dt_end = dt_start + timedelta(seconds=lap_duration)
                endpoint += f"&date<={dt_end.isoformat()}"

            car_data = _get(endpoint)

        # --- Step 3: Build result dict ---
        result = {
            "lap": lap,
            "date": [p.get("date") for p in car_data],
            "speed": [p.get("speed") for p in car_data],
            "rpm": [p.get("rpm") for p in car_data],
            "throttle": [p.get("throttle") for p in car_data],
            "brake": [p.get("brake") for p in car_data],
            "gear": [p.get("n_gear") for p in car_data],
            "drs": [p.get("drs") for p in car_data],
        }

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

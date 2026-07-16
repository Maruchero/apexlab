from ninja import NinjaAPI, Schema
from typing import List, Dict, Any
from .openf1_client import (
    fetch_years,
    fetch_meetings,
    fetch_sessions,
    fetch_drivers,
    fetch_telemetry,
)

api = NinjaAPI()

class MeetingSchema(Schema):
    meeting_key: str
    meeting_name: str
    circuit_short_name: str
    year: int

class SessionSchema(Schema):
    session_key: str
    session_name: str
    session_type: str

class DriverSchema(Schema):
    driver_number: int
    first_name: str
    last_name: str
    team_name: str

@api.get("/years", response=List[int])
def get_years(request):
    return fetch_years()

@api.get("/meetings/{int:year}", response=List[MeetingSchema])
def get_meetings(request, year: int):
    meetings = fetch_meetings(year)
    return [MeetingSchema(
        meeting_key=str(m.get('meeting_key')),
        meeting_name=m.get('meeting_name'),
        circuit_short_name=m.get('circuit_short_name', 'TBA'),
        year=m.get('year')
    ) for m in meetings]

@api.get("/sessions/{str:meeting_key}", response=List[SessionSchema])
def get_sessions(request, meeting_key: str):
    sessions = fetch_sessions(meeting_key)
    return [SessionSchema(
        session_key=str(s.get('session_key')),
        session_name=s.get('session_name'),
        session_type=s.get('session_type')
    ) for s in sessions]

@api.get("/drivers/{str:session_key}", response=List[DriverSchema])
def get_drivers(request, session_key: str):
    drivers = fetch_drivers(session_key)
    return [DriverSchema(
        driver_number=d.get('driver_number'),
        first_name=d.get('first_name', 'Unknown'),
        last_name=d.get('last_name', 'Unknown'),
        team_name=d.get('team_name', 'TBA')
    ) for d in drivers]

@api.get("/telemetry/{str:session_key}/{int:driver_1}/{int:driver_2}/{int:lap_number}", response=Dict[str, Any])
def get_telemetry(request, session_key: str, driver_1: int, driver_2: int, lap_number: int):
    """Fetch telemetry data for two drivers in a given session/lap."""
    driver1_data = fetch_telemetry(session_key, driver_1, lap_number)
    driver2_data = fetch_telemetry(session_key, driver_2, lap_number)
    
    return {
        'driver_1': {
            'number': driver_1,
            'data': driver1_data
        },
        'driver_2': {
            'number': driver_2,
            'data': driver2_data
        }
    }

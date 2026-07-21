from ninja import NinjaAPI, Schema
from ninja.security import django_auth
from ninja.errors import HttpError
from typing import List, Dict, Any, Optional
from django.shortcuts import get_object_or_404
from .models import SavedAnalysis, TelemetryAnnotation, GeneralComment
from .openf1_client import (
    fetch_years,
    fetch_meetings,
    fetch_sessions,
    fetch_drivers,
    fetch_laps,
    fetch_telemetry,
)

api = NinjaAPI()


class MeetingSchema(Schema):
    meeting_key: str
    meeting_name: str
    circuit_short_name: str
    year: int
    country_flag: Optional[str] = None
    circuit_image: Optional[str] = None


class SessionSchema(Schema):
    session_key: str
    session_name: str
    session_type: str


class DriverSchema(Schema):
    driver_number: int
    first_name: str
    last_name: str
    team_name: str
    name_acronym: Optional[str] = None
    headshot_url: Optional[str] = None
    team_colour: Optional[str] = None


class LapSchema(Schema):
    lap_number: int
    lap_duration: Optional[float] = None
    duration_sector_1: Optional[float] = None
    duration_sector_2: Optional[float] = None
    duration_sector_3: Optional[float] = None
    segments_sector_1: Optional[List[Optional[int]]] = None
    segments_sector_2: Optional[List[Optional[int]]] = None
    segments_sector_3: Optional[List[Optional[int]]] = None
    is_pit_out_lap: Optional[bool] = None


@api.get("/years", response=List[int])
def get_years(request):
    return fetch_years()


@api.get("/meetings/{int:year}", response=List[MeetingSchema])
def get_meetings(request, year: int):
    meetings = fetch_meetings(year)
    return [
        MeetingSchema(
            meeting_key=str(m.get("meeting_key")),
            meeting_name=m.get("meeting_name"),
            circuit_short_name=m.get("circuit_short_name", "TBA"),
            year=m.get("year"),
            country_flag=m.get("country_flag"),
            circuit_image=m.get("circuit_image"),
        )
        for m in meetings
    ]


@api.get("/sessions/{str:meeting_key}", response=List[SessionSchema])
def get_sessions(request, meeting_key: str):
    sessions = fetch_sessions(meeting_key)
    return [
        SessionSchema(
            session_key=str(s.get("session_key")),
            session_name=s.get("session_name"),
            session_type=s.get("session_type"),
        )
        for s in sessions
    ]


@api.get("/drivers/{str:session_key}", response=List[DriverSchema])
def get_drivers(request, session_key: str):
    drivers = fetch_drivers(session_key)
    return [
        DriverSchema(
            driver_number=d.get("driver_number"),
            first_name=d.get("first_name", "Unknown"),
            last_name=d.get("last_name", "Unknown"),
            team_name=d.get("team_name", "TBA"),
            name_acronym=d.get("name_acronym"),
            headshot_url=d.get("headshot_url"),
            team_colour=d.get("team_colour"),
        )
        for d in drivers
    ]


@api.get("/laps/{str:session_key}/{int:driver_number}", response=List[LapSchema])
def get_laps(request, session_key: str, driver_number: int):
    laps = fetch_laps(session_key, driver_number)
    return [
        LapSchema(
            lap_number=l.get("lap_number"),
            lap_duration=l.get("lap_duration"),
            duration_sector_1=l.get("duration_sector_1"),
            duration_sector_2=l.get("duration_sector_2"),
            duration_sector_3=l.get("duration_sector_3"),
            segments_sector_1=l.get("segments_sector_1"),
            segments_sector_2=l.get("segments_sector_2"),
            segments_sector_3=l.get("segments_sector_3"),
            is_pit_out_lap=l.get("is_pit_out_lap"),
        )
        for l in laps
        if l.get("lap_number") is not None
    ]


@api.get(
    "/telemetry/{str:session_key}/{int:driver_1}/{int:lap_number_1}/{int:driver_2}/{int:lap_number_2}",
    response=Dict[str, Any],
)
def get_telemetry(
    request,
    session_key: str,
    driver_1: int,
    lap_number_1: int,
    driver_2: int,
    lap_number_2: int,
):
    """Fetch telemetry data for two drivers on specific laps in a given session."""
    driver1_data = fetch_telemetry(session_key, driver_1, lap_number_1)
    driver2_data = fetch_telemetry(session_key, driver_2, lap_number_2)

    return {
        "driver_1": {"number": driver_1, "data": driver1_data},
        "driver_2": {"number": driver_2, "data": driver2_data},
    }


# --- Annotations schemas and endpoints ---
class AnnotationSchema(Schema):
    analysis_id: int
    timestamp: float
    note_text: str


class AnnotationUpdateSchema(Schema):
    note_text: str


class AnnotationOutSchema(Schema):
    id: int
    timestamp: float
    note_text: str
    created_by: str
    created_at: str


@api.post("/annotations", auth=django_auth, response=AnnotationOutSchema)
def create_annotation(request, payload: AnnotationSchema):
    """Create a new telemetry annotation linked to a timestamp."""
    analysis = get_object_or_404(SavedAnalysis, id=payload.analysis_id)
    if analysis.creator != request.user:
        raise HttpError(403, "You are not the creator of this analysis.")
    annotation = TelemetryAnnotation.objects.create(
        analysis=analysis,
        timestamp=payload.timestamp,
        note_text=payload.note_text,
        created_by=request.user,
    )
    return AnnotationOutSchema(
        id=annotation.id,
        timestamp=annotation.timestamp,
        note_text=annotation.note_text,
        created_by=annotation.created_by.username,
        created_at=annotation.created_at.isoformat(),
    )


@api.put(
    "/annotations/{int:annotation_id}", auth=django_auth, response=AnnotationOutSchema
)
def update_annotation(request, annotation_id: int, payload: AnnotationUpdateSchema):
    """Update an existing annotation text if the current user is the owner."""
    annotation = get_object_or_404(TelemetryAnnotation, id=annotation_id)
    if annotation.created_by != request.user:
        raise HttpError(403, "You do not own this annotation.")
    annotation.note_text = payload.note_text
    annotation.save()
    return AnnotationOutSchema(
        id=annotation.id,
        timestamp=annotation.timestamp,
        note_text=annotation.note_text,
        created_by=annotation.created_by.username,
        created_at=annotation.created_at.isoformat(),
    )


@api.delete("/annotations/{int:annotation_id}", auth=django_auth)
def delete_annotation(request, annotation_id: int):
    """Delete an existing annotation if the current user is the owner."""
    annotation = get_object_or_404(TelemetryAnnotation, id=annotation_id)
    if annotation.created_by != request.user:
        raise HttpError(403, "You do not own this annotation.")
    annotation.delete()
    return {"success": True}


# --- Comments schemas and endpoints ---
class CommentSchema(Schema):
    analysis_id: int
    text: str


class CommentOutSchema(Schema):
    id: int
    username: str
    text: str
    created_at: str


@api.post("/comments", auth=django_auth, response=CommentOutSchema)
def create_comment(request, payload: CommentSchema):
    """Create a new general comment on a saved analysis."""
    analysis = get_object_or_404(SavedAnalysis, id=payload.analysis_id)
    comment = GeneralComment.objects.create(
        analysis=analysis, user=request.user, text=payload.text
    )
    # Format created_at to a human readable format
    return CommentOutSchema(
        id=comment.id,
        username=comment.user.username,
        text=comment.text,
        created_at=comment.created_at.strftime("%b %d, %Y, %H:%M"),
    )


# --- Upvote schemas and endpoints ---
class UpvoteOutSchema(Schema):
    upvotes: int
    has_upvoted: bool


@api.post("/analyses/{int:analysis_id}/upvote", auth=django_auth, response=UpvoteOutSchema)
def toggle_upvote(request, analysis_id: int):
    """Toggle the current user's upvote on a specific analysis."""
    analysis = get_object_or_404(SavedAnalysis, id=analysis_id)
    has_upvoted = False
    
    if request.user in analysis.upvotes.all():
        analysis.upvotes.remove(request.user)
    else:
        analysis.upvotes.add(request.user)
        has_upvoted = True
        
    return UpvoteOutSchema(
        upvotes=analysis.total_upvotes,
        has_upvoted=has_upvoted
    )

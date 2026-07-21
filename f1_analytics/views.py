from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import SavedAnalysis
from .openf1_client import fetch_drivers, fetch_session_details, fetch_meeting_details


def index(request):
    """Homepage - shows recent analyses."""
    recent_analyses = SavedAnalysis.objects.all().order_by("-created_at")[:10]
    
    for analysis in recent_analyses:
        analysis.has_upvoted = False
        if request.user.is_authenticated:
            analysis.has_upvoted = analysis.upvotes.filter(id=request.user.id).exists()

    context = {
        "recent_analyses": recent_analyses,
    }
    return render(request, "f1_analytics/index.html", context)


@login_required
def new_analysis(request):
    """Create a new analysis page with cascading dropdowns."""
    if request.method == "POST":
        # Handle form submission
        title = request.POST.get("title")
        session_key = request.POST.get("session_key")
        driver_1 = request.POST.get("driver_1")
        driver_2 = request.POST.get("driver_2")
        lap_number_1 = request.POST.get("lap_number_1")
        lap_number_2 = request.POST.get("lap_number_2")

        # Create analysis and redirect to detail page
        analysis = SavedAnalysis.objects.create(
            creator=request.user,
            title=title or "Untitled Analysis",
            session_key=session_key,
            driver_1=int(driver_1),
            driver_2=int(driver_2),
            lap_number_1=int(lap_number_1) if lap_number_1 else 1,
            lap_number_2=int(lap_number_2) if lap_number_2 else 1,
        )
        return redirect("analysis_detail", analysis_id=analysis.id)

    return render(request, "f1_analytics/new_analysis.html")


def analysis_detail(request, analysis_id):
    """View a saved analysis with telemetry and annotations."""
    analysis = get_object_or_404(SavedAnalysis, id=analysis_id)
    annotations = analysis.annotations.all().order_by("timestamp")
    general_comments = analysis.general_comments.all().order_by("-created_at")

    # Resolve driver acronyms from OpenF1 API
    driver_1_acronym = f"#{analysis.driver_1}"
    driver_2_acronym = f"#{analysis.driver_2}"
    driver_1_headshot = None
    driver_1_color = None
    driver_2_headshot = None
    driver_2_color = None
    try:
        drivers = fetch_drivers(analysis.session_key)
        for d in drivers:
            if d.get("driver_number") == analysis.driver_1:
                acronym = d.get("name_acronym")
                if acronym:
                    driver_1_acronym = acronym
                driver_1_headshot = d.get("headshot_url")
                driver_1_color = d.get("team_colour")
            if d.get("driver_number") == analysis.driver_2:
                acronym = d.get("name_acronym")
                if acronym:
                    driver_2_acronym = acronym
                driver_2_headshot = d.get("headshot_url")
                driver_2_color = d.get("team_colour")
    except Exception:
        pass

    # Resolve session and meeting details from OpenF1 API
    session_name = f"Session {analysis.session_key}"
    meeting_name = "F1 Grand Prix"
    circuit_name = "F1 Circuit"
    country_flag = None
    year = ""
    try:
        session_info = fetch_session_details(analysis.session_key)
        if session_info:
            session_name = session_info.get(
                "session_name", f"Session {analysis.session_key}"
            )
            meeting_key = session_info.get("meeting_key")
            if meeting_key:
                meeting_info = fetch_meeting_details(meeting_key)
                if meeting_info:
                    meeting_name = meeting_info.get("meeting_name", "F1 Grand Prix")
                    circuit_name = meeting_info.get("circuit_short_name", "F1 Circuit")
                    country_flag = meeting_info.get("country_flag")
                    year = meeting_info.get("year", "")
    except Exception:
        pass

    has_upvoted = False
    if request.user.is_authenticated:
        has_upvoted = analysis.upvotes.filter(id=request.user.id).exists()

    context = {
        "analysis": analysis,
        "annotations": annotations,
        "general_comments": general_comments,
        "driver_1_acronym": driver_1_acronym,
        "driver_2_acronym": driver_2_acronym,
        "driver_1_headshot": driver_1_headshot,
        "driver_1_color": driver_1_color,
        "driver_2_headshot": driver_2_headshot,
        "driver_2_color": driver_2_color,
        "session_name": session_name,
        "meeting_name": meeting_name,
        "circuit_name": circuit_name,
        "country_flag": country_flag,
        "year": year,
        "has_upvoted": has_upvoted,
    }
    return render(request, "f1_analytics/analysis_detail.html", context)


def register_view(request):
    """Register a new user account."""
    if request.user.is_authenticated:
        return redirect("index")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("index")
    else:
        form = UserCreationForm()
    return render(request, "f1_analytics/register.html", {"form": form})


def login_view(request):
    """Log in an existing user."""
    if request.user.is_authenticated:
        return redirect("index")
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get("next", "index")
            return redirect(next_url)
    else:
        form = AuthenticationForm()
    return render(request, "f1_analytics/login.html", {"form": form})


def logout_view(request):
    """Log out the current user."""
    logout(request)
    return redirect("index")

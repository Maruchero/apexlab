from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import SavedAnalysis


def index(request):
    """Homepage - shows recent analyses."""
    recent_analyses = SavedAnalysis.objects.all().order_by('-created_at')[:10]
    context = {
        'recent_analyses': recent_analyses,
    }
    return render(request, 'f1_analytics/index.html', context)


@login_required
def new_analysis(request):
    """Create a new analysis page with cascading dropdowns."""
    if request.method == 'POST':
        # Handle form submission
        title = request.POST.get('title')
        session_key = request.POST.get('session_key')
        driver_1 = request.POST.get('driver_1')
        driver_2 = request.POST.get('driver_2')
        lap_number = request.POST.get('lap_number')
        
        # Create analysis and redirect to detail page
        analysis = SavedAnalysis.objects.create(
            creator=request.user,
            title=title or 'Untitled Analysis',
            session_key=session_key,
            driver_1=int(driver_1),
            driver_2=int(driver_2),
            lap_number=int(lap_number) if lap_number else 1,
        )
        return redirect('analysis_detail', analysis_id=analysis.id)
    
    return render(request, 'f1_analytics/new_analysis.html')


def analysis_detail(request, analysis_id):
    """View a saved analysis with telemetry and annotations."""
    analysis = get_object_or_404(SavedAnalysis, id=analysis_id)
    annotations = analysis.annotations.all().order_by('timestamp')
    general_comments = analysis.general_comments.all().order_by('-created_at')
    
    context = {
        'analysis': analysis,
        'annotations': annotations,
        'general_comments': general_comments,
    }
    return render(request, 'f1_analytics/analysis_detail.html', context)

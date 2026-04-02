from django.shortcuts import render

# Create your views here.
def home(request):
    return render(request,'../templates/home.html')

from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import LoginForm, RegisterForm  # Adjust this if your form import path differs

def login_view(request):
    active_card = 'login'
    login_error = None
    form = LoginForm(request, data=request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            login(request, form.get_user())
            return redirect("dashboard")  # Use named URL, not template
        else:
            login_error = "Invalid credentials. Please try again."

    return render(request, "authentication.html", {
        "active_card": active_card,
        "login_form": form,
        "login_error": login_error,
    })

def register_view(request):
    active_card = 'register'
    form = RegisterForm(request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()
            login(request, user)
            return redirect("dashboard")  # Again, redirect to named URL
        # else fall through to show errors

    return render(request, "authentication.html", {
        "active_card": active_card,
        "form": form,
    })

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import JobApplication, ResumeUpload, ResumeScore

@login_required
def dashboard_view(request):
    user = request.user
    applications_count = JobApplication.objects.filter(user=user).count()
    recommended_jobs_count = 8  # You can replace this with actual logic
    resume_score = ResumeScore.objects.filter(user=user).order_by('-generated_at').first()
    recent_apps = JobApplication.objects.filter(user=user).order_by('-applied_on')[:5]
    resume_upload = ResumeUpload.objects.filter(user=user).order_by('-uploaded_at').first()

    context = {
        "username": user.full_name or user.username,
        "applications_count": applications_count,
        "recommended_jobs_count": recommended_jobs_count,
        "resume_score": resume_score.score if resume_score else 0,
        "recent_apps": recent_apps,
        "resume_upload": resume_upload,
    }
    return render(request, "dashboard.html", context)


from .models import ResumeUpload, ResumeScore
from .utils import analyze_resume
from .forms import ResumeUploadForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

@login_required
def resume_upload_view(request):
    feedback_data = None
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.file_name = resume.file.name
            resume.save()

            # Analyze with Gemini
            result = analyze_resume(resume.file.path)

            ResumeScore.objects.create(
                user=request.user,
                score=result.get('score', 0),
                feedback='\n\n'.join(result.get('feedback', [])),  # store as multi-paragraph text
                skills=result.get('present_skills', [])
            )
            return redirect('resume_upload')
    else:
        form = ResumeUploadForm()

    latest_score = ResumeScore.objects.filter(user=request.user).order_by('-generated_at').first()

    return render(request, 'resume_upload.html', {
        'form': form,
        'sample_score': latest_score.score if latest_score else None,
        'feedback_list': latest_score.feedback.split('\n\n') if latest_score else [],
        'skills_extracted': latest_score.skills if latest_score else [],
    })


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import CoverLetter
from .utils import generate_cover_letter_ai  # Custom utility you’ll define

@login_required
def generate_cover_letter_view(request):
    cover_letter_text = None
    if request.method == 'POST':
        job_title = request.POST.get('job_title')
        company_name = request.POST.get('company_name')

        cover_letter_text = generate_cover_letter_ai(request.user, job_title, company_name)

        CoverLetter.objects.create(
            user=request.user,
            job_title=job_title,
            company_name=company_name,
            content=cover_letter_text
        )

    return render(request, 'cover_letter.html', {
        'cover_letter': cover_letter_text
    })


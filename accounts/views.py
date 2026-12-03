from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from applications.models import Application
from .decorators import role_required
from .forms import ApplicantRegistrationForm
from .models import User


def home(request):
    return render(request, "home.html")


def register_applicant(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")

    if request.method == "POST":
        form = ApplicantRegistrationForm(request.POST)
        if form.is_valid():
            applicant = form.save()
            login(request, applicant)
            return redirect("accounts:applicant_dashboard")
    else:
        form = ApplicantRegistrationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request):
    if request.user.role == User.Role.HR_ADMIN or request.user.is_superuser:
        return redirect("accounts:hr_dashboard")
    return redirect("accounts:applicant_dashboard")


@role_required(User.Role.APPLICANT)
def applicant_dashboard(request):
    applications = (
        Application.objects.filter(applicant=request.user)
        .select_related("job")
        .order_by("-submitted_at")
    )
    return render(
        request,
        "accounts/applicant_dashboard.html",
        {"applications": applications},
    )


@role_required(User.Role.HR_ADMIN)
def hr_dashboard(request):
    return render(request, "accounts/hr_dashboard.html")
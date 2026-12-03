from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required
from accounts.models import User

from .forms import JobPostForm
from .models import JobPost


@role_required(User.Role.APPLICANT)
def open_job_list(request):
    jobs = JobPost.objects.filter(is_open=True)
    return render(request, "jobs/open_list.html", {"jobs": jobs})


@role_required(User.Role.APPLICANT)
def open_job_detail(request, pk):
    job = get_object_or_404(JobPost, pk=pk, is_open=True)
    return render(request, "jobs/open_detail.html", {"job": job})


@role_required(User.Role.HR_ADMIN)
def manage_job_list(request):
    jobs = JobPost.objects.all()
    return render(request, "jobs/manage_list.html", {"jobs": jobs})


@role_required(User.Role.HR_ADMIN)
def create_job(request):
    if request.method == "POST":
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.created_by = request.user
            job.save()
            return redirect("jobs:manage_list")
    else:
        form = JobPostForm()
    return render(request, "jobs/job_form.html", {"form": form, "page_title": "Create job"})


@role_required(User.Role.HR_ADMIN)
def edit_job(request, pk):
    job = get_object_or_404(JobPost, pk=pk)
    if request.method == "POST":
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect("jobs:manage_list")
    else:
        form = JobPostForm(instance=job)
    return render(request, "jobs/job_form.html", {"form": form, "page_title": "Edit job"})
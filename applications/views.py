from django.db import IntegrityError, transaction
from django.http import FileResponse
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import User
from jobs.models import JobPost
from screening.application_processing import process_application

from .forms import ApplicationSubmissionForm
from .models import Application
from .export import application_results_csv
from screening.config import SCORE_CONFIGURATION, SCORE_WEIGHTS
from screening.review import score_applications_for_job, sort_review_rows


@role_required(User.Role.APPLICANT)
def submit_application(request, job_id):
    job = get_object_or_404(JobPost, pk=job_id, is_open=True)
    if Application.objects.filter(applicant=request.user, job=job).exists():
        return render(
            request,
            "applications/already_applied.html",
            {"job": job},
            status=409,
        )

    if request.method == "POST":
        form = ApplicationSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.applicant = request.user
            application.job = job
            application.synthetic_data_confirmed = True
            try:
                with transaction.atomic():
                    application.save()
                    process_application(application)
            except IntegrityError:
                if application.resume:
                    application.resume.delete(save=False)
                return render(
                    request,
                    "applications/already_applied.html",
                    {"job": job},
                    status=409,
                )
            return redirect("accounts:applicant_dashboard")
    else:
        form = ApplicationSubmissionForm()

    return render(
        request,
        "applications/submit.html",
        {"form": form, "job": job},
    )


@role_required(User.Role.HR_ADMIN)
def hr_application_list(request):
    applications = (
        Application.objects.select_related("applicant", "job")
        .order_by("-submitted_at")
    )
    return render(
        request,
        "applications/hr_list.html",
        {"applications": applications},
    )


@role_required(User.Role.HR_ADMIN)
def hr_application_evidence(request, application_id):
    application = get_object_or_404(
        Application.objects.select_related("applicant", "job").prefetch_related("evidence_records"),
        pk=application_id,
    )
    return render(
        request,
        "applications/hr_evidence.html",
        {
            "application": application,
            "application_statuses": Application.Status.choices,
        },
    )


@role_required(User.Role.HR_ADMIN)
def hr_application_resume(request, application_id):
    application = get_object_or_404(Application, pk=application_id)
    try:
        resume_file = application.resume.open("rb")
    except (OSError, ValueError):
        return render(
            request,
            "applications/resume_unavailable.html",
            {"application": application},
            status=404,
        )
    response = FileResponse(
        resume_file,
        as_attachment=True,
        filename=f"{application.applicant_id:06d}-synthetic-resume.{application.resume.name.rsplit('.', 1)[-1]}",
        content_type="application/octet-stream",
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response


@role_required(User.Role.HR_ADMIN)
def hr_job_review(request, job_id):
    job = get_object_or_404(JobPost, pk=job_id)
    method = request.GET.get("sort", "proposed")
    rows = sort_review_rows(score_applications_for_job(job), method)
    return render(
        request,
        "applications/hr_job_review.html",
        {
            "job": job,
            "rows": rows,
            "sort_method": method if method in {"keyword", "proposed"} else "proposed",
            "score_configuration": SCORE_CONFIGURATION,
            "score_weights": SCORE_WEIGHTS,
            "application_statuses": Application.Status.choices,
        },
    )


@role_required(User.Role.HR_ADMIN)
@require_POST
def update_application_status(request, application_id):
    application = get_object_or_404(Application, pk=application_id)
    new_status = request.POST.get("status")
    valid_statuses = {value for value, _label in Application.Status.choices}
    if new_status not in valid_statuses:
        return HttpResponseBadRequest("Unknown application review status.")
    application.status = new_status
    application.save(update_fields=("status",))
    return redirect("applications:hr_evidence", application_id=application.pk)


@role_required(User.Role.HR_ADMIN)
def export_job_applications(request, job_id):
    job = get_object_or_404(JobPost, pk=job_id)
    return application_results_csv(job)
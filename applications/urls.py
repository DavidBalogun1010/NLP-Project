from django.urls import path

from . import views

app_name = "applications"

urlpatterns = [
    path("jobs/<int:job_id>/apply/", views.submit_application, name="submit"),
    path("hr/applications/", views.hr_application_list, name="hr_list"),
    path("hr/jobs/<int:job_id>/applications/", views.hr_job_review, name="hr_job_review"),
    path(
        "hr/jobs/<int:job_id>/applications/export.csv",
        views.export_job_applications,
        name="hr_job_export",
    ),
    path(
        "hr/applications/<int:application_id>/status/",
        views.update_application_status,
        name="update_status",
    ),
    path(
        "hr/applications/<int:application_id>/evidence/",
        views.hr_application_evidence,
        name="hr_evidence",
    ),
    path(
        "hr/applications/<int:application_id>/resume/",
        views.hr_application_resume,
        name="hr_resume",
    ),
]
from django.urls import path

from . import views

app_name = "jobs"

urlpatterns = [
    path("jobs/", views.open_job_list, name="open_list"),
    path("jobs/<int:pk>/", views.open_job_detail, name="open_detail"),
    path("hr/jobs/", views.manage_job_list, name="manage_list"),
    path("hr/jobs/new/", views.create_job, name="create"),
    path("hr/jobs/<int:pk>/edit/", views.edit_job, name="edit"),
]
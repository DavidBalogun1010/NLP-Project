from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("", views.home, name="home"),
    path("accounts/login/", LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("accounts/logout/", LogoutView.as_view(), name="logout"),
    path("accounts/register/", views.register_applicant, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("applicant/", views.applicant_dashboard, name="applicant_dashboard"),
    path("hr/", views.hr_dashboard, name="hr_dashboard"),
]
from django.contrib.auth.forms import UserCreationForm

from .models import User


class ApplicantRegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)

    def save(self, commit=True):
        applicant = super().save(commit=False)
        applicant.role = User.Role.APPLICANT
        if commit:
            applicant.save()
        return applicant
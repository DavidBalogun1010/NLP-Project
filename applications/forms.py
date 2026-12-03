from django import forms

from .models import Application
from .upload_validation import validate_resume_upload


class ApplicationSubmissionForm(forms.ModelForm):
    synthetic_data_confirmation = forms.BooleanField(
        required=True,
        label="I confirm this is a fictional synthetic CV created for research testing.",
    )

    class Meta:
        model = Application
        fields = ("resume",)
        labels = {"resume": "Synthetic CV (PDF or DOCX, maximum 5 MB)"}

    def clean_resume(self):
        uploaded_file = self.cleaned_data["resume"]
        validate_resume_upload(uploaded_file)
        return uploaded_file
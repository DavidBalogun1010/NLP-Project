from django import forms

from .models import JobPost


class JobPostForm(forms.ModelForm):
    class Meta:
        model = JobPost
        fields = (
            "title",
            "description",
            "required_skills",
            "preferred_skills",
            "qualifications",
            "experience_criteria",
            "eligibility_rules",
            "is_open",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 8}),
            "required_skills": forms.Textarea(attrs={"rows": 4}),
            "preferred_skills": forms.Textarea(attrs={"rows": 4}),
            "qualifications": forms.Textarea(attrs={"rows": 4}),
            "experience_criteria": forms.Textarea(attrs={"rows": 4}),
            "eligibility_rules": forms.Textarea(attrs={"rows": 4}),
        }
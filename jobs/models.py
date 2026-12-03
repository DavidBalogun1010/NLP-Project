from django.conf import settings
from django.db import models


class JobPost(models.Model):
    title = models.CharField(max_length=160)
    description = models.TextField()
    required_skills = models.TextField(
        blank=True,
        help_text="Enter one illustrative, job-related skill per line.",
    )
    preferred_skills = models.TextField(
        blank=True,
        help_text="Enter one illustrative, job-related preferred skill per line.",
    )
    qualifications = models.TextField(
        blank=True,
        help_text="Enter one illustrative, job-related qualification per line.",
    )
    experience_criteria = models.TextField(
        blank=True,
        help_text="Enter one illustrative experience criterion per line.",
    )
    eligibility_rules = models.TextField(
        blank=True,
        help_text="Enter one illustrative mandatory rule per line; these are not automatic rejection rules.",
    )
    is_open = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="job_posts",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at", "title")

    def __str__(self):
        return self.title
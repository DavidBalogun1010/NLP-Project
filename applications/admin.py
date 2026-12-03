from django.contrib import admin

from .models import Application, EvidenceRecord


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("id", "applicant", "job", "status", "synthetic_data_confirmed", "submitted_at")
    list_filter = ("status", "synthetic_data_confirmed", "submitted_at")
    search_fields = ("applicant__username", "job__title")
    readonly_fields = (
        "applicant",
        "job",
        "resume",
        "synthetic_data_confirmed",
        "status",
        "extraction_status",
        "extraction_error",
        "extraction_time_ms",
        "extracted_at",
        "submitted_at",
    )
    fields = readonly_fields
    actions = None

    def has_add_permission(self, request):
        return False


@admin.register(EvidenceRecord)
class EvidenceRecordAdmin(admin.ModelAdmin):
    list_display = ("application", "category", "criterion", "status", "matched_phrase")
    list_filter = ("category", "status", "dictionary_version")
    search_fields = ("criterion", "matched_phrase", "snippet")
    readonly_fields = (
        "application",
        "category",
        "criterion",
        "status",
        "matched_phrase",
        "snippet",
        "dictionary_version",
    )
    fields = readonly_fields
    actions = None

    def has_add_permission(self, request):
        return False
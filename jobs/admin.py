from django.contrib import admin

from .models import JobPost


@admin.register(JobPost)
class JobPostAdmin(admin.ModelAdmin):
    list_display = ("title", "is_open", "created_by", "created_at", "updated_at")
    list_filter = ("is_open", "created_at")
    search_fields = ("title", "description")
    readonly_fields = ("created_at", "updated_at")
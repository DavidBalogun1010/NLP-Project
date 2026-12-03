from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class PortalUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Portal access", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Portal access", {"fields": ("role",)}),)
    list_display = (*UserAdmin.list_display, "role")
    list_filter = (*UserAdmin.list_filter, "role")
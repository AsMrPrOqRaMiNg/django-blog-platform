from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "github_url", "linkedin_url", "website_url")
    search_fields = ("user__username", "user__email", "bio")

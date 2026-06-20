from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'age', 'is_verified', 'is_admin', 'karma', 'premium_badge']
    list_editable = ['is_verified', 'is_admin', 'premium_badge']
    search_fields = ['user__username']
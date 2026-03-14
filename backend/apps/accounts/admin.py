from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, CandidateProfile, EmployerProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display   = ['email', 'first_name', 'last_name', 'role', 'is_active']
    list_filter    = ['role', 'is_active']
    search_fields  = ['email', 'first_name', 'last_name']
    ordering       = ['-date_joined']
    fieldsets = (
        ('Connexion',          {'fields': ('email', 'password')}),
        ('Infos personnelles', {'fields': ('first_name', 'last_name', 'phone', 'role')}),
        ('Permissions',        {'fields': ('is_active', 'is_staff', 'is_superuser')}),
        ('Dates',              {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields':  ('email', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
    )
    readonly_fields = ['last_login', 'date_joined']


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'title', 'location', 'is_open_to_work']
    search_fields = ['user__email', 'user__first_name', 'title']


@admin.register(EmployerProfile)
class EmployerProfileAdmin(admin.ModelAdmin):
    list_display  = ['company_name', 'user', 'industry', 'is_verified']
    list_filter   = ['is_verified']
    search_fields = ['company_name', 'user__email']

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'email', 'first_name', 'last_name', 'student_id', 'faculty', 'role', 'is_staff')
    list_filter = ('groups', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'student_id')
    fieldsets = UserAdmin.fieldsets + (
        ('Student Information', {'fields': ('student_id', 'faculty')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Student Information', {'fields': ('first_name', 'last_name', 'email', 'student_id', 'faculty')}),
    )

    @admin.display(description='Role')
    def role(self, obj):
        return ', '.join(obj.groups.values_list('name', flat=True)) or '-'

from django.contrib import admin
from django.utils import timezone

from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'position', 'student', 'status', 'reviewed_by', 'created_at')
    list_filter = ('status', 'student__faculty')
    search_fields = ('company_name', 'position', 'student__username', 'student__student_id')
    list_select_related = ('student', 'reviewed_by')
    actions = ('approve_selected', 'reject_selected')

    def _set_status(self, request, queryset, status):
        updated = queryset.update(status=status, reviewed_by=request.user, reviewed_at=timezone.now())
        self.message_user(request, f"{updated} request(s) marked as {status.lower()}.")

    @admin.action(description='Approve selected requests')
    def approve_selected(self, request, queryset):
        self._set_status(request, queryset, InternshipRequest.Status.APPROVED)

    @admin.action(description='Reject selected requests')
    def reject_selected(self, request, queryset):
        self._set_status(request, queryset, InternshipRequest.Status.REJECTED)

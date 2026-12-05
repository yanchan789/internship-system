from django.conf import settings
from django.db import models


class InternshipRequestQuerySet(models.QuerySet):
    def pending(self):
        return self.filter(status=InternshipRequest.Status.PENDING)

    def reviewable_by(self, user):
        """Requests a reviewer may act on. Lecturers with a faculty only see students from the same faculty."""
        if user.is_superuser or user.groups.filter(name='Admin').exists():
            return self.all()
        if user.faculty:
            return self.filter(student__faculty=user.faculty)
        return self.all()


class InternshipRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='internship_requests')
    company_name = models.CharField(max_length=150)
    position = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='reviewed_requests')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = InternshipRequestQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.company_name} - {self.position} ({self.student.username})"

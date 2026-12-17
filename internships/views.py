from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from rest_framework import generics, permissions

from accounts.roles import role_required

from .forms import InternshipRequestForm
from .models import InternshipRequest
from .permissions import IsOwnerOrAdminOrReadOnly
from .serializers import InternshipRequestSerializer


# ---- Lab 06: REST API (DRF Generic Views) ----

# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        queryset = super().get_queryset().visible_to(self.request.user)
        # Challenge B: /api/v1/internships/?status=APPROVED
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status.upper())
        return queryset.select_related('student')

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset().visible_to(self.request.user)
        return queryset.select_related('student')


# ---- Lab 05: HTML pages ----


@role_required('Student')
def request_create(request):
    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.student = request.user
            item.save()
            messages.success(request, f"Request for {item.position} at {item.company_name} was sent.")
            return redirect('dashboard')
    else:
        form = InternshipRequestForm()
    return render(request, 'internships/request_form.html', {'form': form})


@require_POST
@role_required('Lecturer', 'Admin')
def request_review(request, pk):
    item = get_object_or_404(InternshipRequest.objects.pending().reviewable_by(request.user), pk=pk)
    decision = request.POST.get('decision')
    if decision not in ('approve', 'reject'):
        messages.error(request, "Unknown decision.")
    else:
        item.status = InternshipRequest.Status.APPROVED if decision == 'approve' else InternshipRequest.Status.REJECTED
        item.reviewed_by = request.user
        item.reviewed_at = timezone.now()
        item.save(update_fields=['status', 'reviewed_by', 'reviewed_at'])
        messages.success(request, f"{item.student.username}'s request ({item.company_name}) was {item.get_status_display().lower()}.")
    nxt = request.POST.get('next')
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect('lecturer_dashboard')

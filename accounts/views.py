from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db.models import Count

from internships.models import InternshipRequest

from .forms import CustomUserCreationForm
from .models import CustomUser
from .roles import get_role


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def dashboard(request):
    # Challenge C: the widgets change with the user's role
    role = get_role(request.user)
    context = {'user': request.user, 'role': role}
    if role == 'Student':
        context['my_requests'] = request.user.internship_requests.select_related('reviewed_by')
    elif role == 'Lecturer':
        context['review_queue'] = (InternshipRequest.objects.pending().reviewable_by(request.user)
                                   .select_related('student'))
    elif role == 'Admin':
        context['role_counts'] = {name: CustomUser.objects.filter(groups__name=name).count()
                                  for name in ('Student', 'Lecturer', 'Admin')}
        context['total_users'] = CustomUser.objects.count()
        context['status_counts'] = dict(InternshipRequest.objects.values_list('status').annotate(n=Count('id')))
        context['recent_users'] = CustomUser.objects.order_by('-date_joined')[:5]
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile(request):
    # Challenge A: only logged-in users; guests are redirected to the login page
    return render(request, 'accounts/profile.html', {'role': get_role(request.user)})


def register(request):
    # Challenge B: sign up with student_id and faculty, then log in as a Student
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            login(request, user)
            messages.success(request, f"Account created. Welcome, {user.username}!")
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def lecturer_dashboard(request):
    # Check if user belongs to 'Lecturer' group or is superuser
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied  # Triggers 403 Forbidden Response
    queue = InternshipRequest.objects.pending().reviewable_by(request.user).select_related('student')
    reviewed = (InternshipRequest.objects.exclude(status=InternshipRequest.Status.PENDING)
                .filter(reviewed_by=request.user).select_related('student')[:5])
    return render(request, 'accounts/lecturer_dashboard.html', {'queue': queue, 'reviewed': reviewed})

from django.urls import path

from . import views
from .views import InternshipRequestDetailView, InternshipRequestListCreateView

urlpatterns = [
    # Lab 05 HTML pages
    path('requests/new/', views.request_create, name='request_create'),
    path('requests/<int:pk>/review/', views.request_review, name='request_review'),

    # Lab 06 REST API
    path('api/v1/internships/', InternshipRequestListCreateView.as_view(), name='internship-list-create'),
    path('api/v1/internships/<int:pk>/', InternshipRequestDetailView.as_view(), name='internship-detail'),
]

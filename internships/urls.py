from django.urls import path

from . import views

urlpatterns = [
    path('requests/new/', views.request_create, name='request_create'),
    path('requests/<int:pk>/review/', views.request_review, name='request_review'),
]

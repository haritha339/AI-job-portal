from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('display_login/', views.display_login, name='display_login'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('resume/', views.resume_view, name='resume'),
    path('apply/<slug:slug>/', views.apply_view, name='apply'),
    path('certifications/', views.certification_view, name='certifications'),
]

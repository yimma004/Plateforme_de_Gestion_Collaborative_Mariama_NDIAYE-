from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('statistics/', views.statistics, name='statistics'),
    path('prime/', views.prime_evaluation, name='prime'),
    path('mockups/', views.mockups_index, name='mockups_index'),
    path('mockups/login/', views.mockup_login, name='mockup_login'),
    path('mockups/profile/', views.mockup_profile, name='mockup_profile'),
    path('mockups/dashboard/', views.mockup_dashboard, name='mockup_dashboard'),
    path('mockups/project-detail/', views.mockup_project_detail, name='mockup_project_detail'),
    path('mockups/stats/', views.mockup_stats, name='mockup_stats'),
    path('mockups/mobile/', views.mockup_mobile, name='mockup_mobile'),
]

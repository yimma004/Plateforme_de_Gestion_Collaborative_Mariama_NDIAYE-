from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .api_views import RegisterAPIView, MeAPIView, UserListAPIView

urlpatterns = [
    path('auth/register/', RegisterAPIView.as_view(), name='api-register'),
    path('auth/token/', TokenObtainPairView.as_view(), name='api-token'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='api-token-refresh'),
    path('auth/me/', MeAPIView.as_view(), name='api-me'),
    path('users/', UserListAPIView.as_view(), name='api-users'),
]

from django.urls import path
from .views import RegisterView, ProfileView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='api-register'),
    path('me/', ProfileView.as_view(), name='api-profile'),
]

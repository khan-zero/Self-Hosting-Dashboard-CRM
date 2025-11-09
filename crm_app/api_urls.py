from django.urls import path
from . import views

urlpatterns = [
    path('widgets/', views.DashboardWidgetAPI.as_view(), name='api_widgets'),
]

from django.urls import path
from . import views

urlpatterns = [
    path('', views.arm_dashboard, name='arm_home'),
]
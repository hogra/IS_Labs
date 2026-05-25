from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # ВНИМАНИЕ: здесь должны быть угловые скобки < >, а не квадратные!
    path('waybill/<int:pk>/delete/', views.delete_waybill, name='delete_waybill'),
    path('driver/<int:pk>/delete/', views.delete_driver, name='delete_driver'),
]
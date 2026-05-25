from django.urls import path
import views  # Изменено с . import views на абсолютный импорт

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('save/', views.save_employee, name='save'),
    path('delete/<int:pk>/', views.delete_employee, name='delete'),
]
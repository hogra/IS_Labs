from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('report/goods/', views.goods_balance_report, name='goods_report'),
    path('report/advances/', views.advance_holders_report, name='advances_report'),
    path('report/expenses/', views.expenses_report, name='expenses_report'),
]
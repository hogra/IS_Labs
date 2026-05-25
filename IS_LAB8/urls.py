from django.urls import path
from reports import views

urlpatterns = [
    path("", views.index_view, name="index"),
    path("materials/", views.materials_view, name="materials"),
]
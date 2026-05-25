from django.shortcuts import render
from .models import Material

def index_view(request):
    """Отображение главной страницы выбора отчетов."""
    return render(request, "index.html")


def materials_view(request):
    """Отображение печатной формы справочника материалов (Вариант 1)."""
    materials = Material.objects.all().order_by("code")
    return render(request, "materials.html", {"materials": materials})
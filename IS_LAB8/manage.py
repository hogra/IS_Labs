import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")


def create_sample_data():
    from reports.models import Material

    if Material.objects.exists():
        return

    print("→ Создание тестовых данных...")

    materials_data = [
        {"code": "MAT-001", "name": "Кирпич строительный облицовочный", "accounting_account": "10.01"},
        {"code": "MAT-002", "name": "Цемент М500 (мешок 50 кг)", "accounting_account": "10.01"},
        {"code": "MAT-003", "name": "Кабель силовой медный ВВГнг", "accounting_account": "10.02"},
        {"code": "MAT-004", "name": "Гвозди строительные 100мм", "accounting_account": "10.01"},
        {"code": "MAT-005", "name": "Спецодежда зимняя (комплект)", "accounting_account": "10.10"},
        {"code": "MAT-006", "name": "Грунтовка глубокого проникновения", "accounting_account": "10.01"},
    ]
    for m in materials_data:
        Material.objects.get_or_create(code=m["code"],
                                       defaults={"name": m["name"], "accounting_account": m["accounting_account"]})


if __name__ == "__main__":
    import django

    django.setup()

    from django.core.management import call_command

    call_command("makemigrations", "reports", interactive=False)

    call_command("migrate", interactive=False)

    create_sample_data()

    sys.argv = ["manage.py", "runserver", "127.0.0.1:8000"]
    execute_from_command_line = django.core.management.execute_from_command_line

    print("\n" + "=" * 60)
    print("http://127.0.0.1:8000")
    print("=" * 60 + "\n")

    execute_from_command_line(sys.argv)
"""
Скрипт для наполнения базы данных тестовыми данными
в соответствии с заданием лабораторной работы.

Запуск: python seed_data.py
"""
import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal

# Настраиваем окружение Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'IS_LAB9.settings')
django.setup()

from fleet.models import Employee, Automobile, Driver, Waybill


def seed_database():
    print("🚀 Начинаем наполнение базы данных...")

    # Очищаем старые данные (чтобы при повторном запуске не было дублей)
    print("🗑️  Очистка старых данных...")
    Waybill.objects.all().delete()
    Driver.objects.all().delete()
    Automobile.objects.all().delete()
    Employee.objects.all().delete()

    # =========================================================================
    # 1. СПРАВОЧНИК «СОТРУДНИКИ»
    # =========================================================================
    print("👤 Создание сотрудников...")
    emp_ivanov = Employee.objects.create(fullname="Иванов Иван Иванович")
    emp_petrov = Employee.objects.create(fullname="Петров Петр Петрович")
    emp_sidorov = Employee.objects.create(fullname="Сидоров Сидор Сидорович")
    emp_kuznetsov = Employee.objects.create(fullname="Кузнецов Алексей Сергеевич")

    # =========================================================================
    # 2. СПРАВОЧНИК «АВТОМОБИЛИ»
    # =========================================================================
    print("🚗 Создание автомобилей...")
    # Норма расхода: 8 л / 100 км = 0.080 л/км
    auto_toyota = Automobile.objects.create(
        brand="Toyota Camry",
        license_plate="А111АА 77",
        year=2022,
        fuel_rate=Decimal('0.080')
    )
    # 10 л / 100 км = 0.100 л/км
    auto_bmw = Automobile.objects.create(
        brand="BMW X5",
        license_plate="В222ВВ 77",
        year=2023,
        fuel_rate=Decimal('0.100')
    )
    # 12 л / 100 км = 0.120 л/км
    auto_mercedes = Automobile.objects.create(
        brand="Mercedes-Benz E-Class",
        license_plate="С333СС 77",
        year=2021,
        fuel_rate=Decimal('0.120')
    )
    # 7 л / 100 км = 0.070 л/км
    auto_kia = Automobile.objects.create(
        brand="Kia Rio",
        license_plate="Е444ЕЕ 77",
        year=2020,
        fuel_rate=Decimal('0.070')
    )

    # =========================================================================
    # 3. СПРАВОЧНИК «ВОДИТЕЛИ» (Связи Сотрудник <-> Автомобиль)
    # =========================================================================
    print("🔗 Создание связей водитель-автомобиль...")

    # ✅ ТРЕБОВАНИЕ: У одного водителя (Иванов) два автомобиля
    drv_ivanov_toyota = Driver.objects.create(employee=emp_ivanov, automobile=auto_toyota)
    drv_ivanov_bmw = Driver.objects.create(employee=emp_ivanov, automobile=auto_bmw)

    # ✅ ТРЕБОВАНИЕ: Один автомобиль (Toyota) с двумя водителями
    drv_petrov_toyota = Driver.objects.create(employee=emp_petrov, automobile=auto_toyota)

    # Остальные водители
    drv_sidorov_mercedes = Driver.objects.create(employee=emp_sidorov, automobile=auto_mercedes)
    drv_kuznetsov_kia = Driver.objects.create(employee=emp_kuznetsov, automobile=auto_kia)

    # =========================================================================
    # 4. ДОКУМЕНТ «ПУТЕВОЙ ЛИСТ»
    # =========================================================================
    print("📋 Создание путевых листов...")

    base_date = datetime(2026, 5, 20, 8, 0, 0)  # Базовая дата для рейсов

    # --- Иванов (ездит на ДВУХ авто, суммарный пробег должен быть БОЛЬШЕ всех) ---
    # Рейс 1 на Toyota: 150 км
    Waybill.objects.create(
        driver=drv_ivanov_toyota,
        departure_time=base_date,
        arrival_time=base_date + timedelta(hours=3),
        initial_mileage=Decimal('10000.0'),
        final_mileage=Decimal('10150.0')
    )
    # Рейс 2 на BMW: 200 км
    Waybill.objects.create(
        driver=drv_ivanov_bmw,
        departure_time=base_date + timedelta(days=1),
        arrival_time=base_date + timedelta(days=1, hours=4),
        initial_mileage=Decimal('5000.0'),
        final_mileage=Decimal('5200.0')
    )
    # Рейс 3 на Toyota: 100 км
    Waybill.objects.create(
        driver=drv_ivanov_toyota,
        departure_time=base_date + timedelta(days=2),
        arrival_time=base_date + timedelta(days=2, hours=2),
        initial_mileage=Decimal('10150.0'),
        final_mileage=Decimal('10250.0')
    )
    # Итого у Иванова: 150 + 200 + 100 = 450 км (САМЫЙ БОЛЬШОЙ ПРОБЕГ)

    # --- Петров (ездит на Toyota, которая имеет ДВУХ водителей) ---
    # Рейс 1: 80 км
    Waybill.objects.create(
        driver=drv_petrov_toyota,
        departure_time=base_date + timedelta(days=1, hours=5),
        arrival_time=base_date + timedelta(days=1, hours=7),
        initial_mileage=Decimal('10250.0'),
        final_mileage=Decimal('10330.0')
    )
    # Рейс 2: 120 км
    Waybill.objects.create(
        driver=drv_petrov_toyota,
        departure_time=base_date + timedelta(days=3),
        arrival_time=base_date + timedelta(days=3, hours=3),
        initial_mileage=Decimal('10330.0'),
        final_mileage=Decimal('10450.0')
    )
    # Итого у Петрова: 80 + 120 = 200 км
    # Toyota суммарно: (150+100 от Иванова) + (200 от Петрова) = 450 км * 0.080 = 36 литров

    # --- Сидоров ---
    # Рейс 1: 180 км
    Waybill.objects.create(
        driver=drv_sidorov_mercedes,
        departure_time=base_date + timedelta(days=2, hours=4),
        arrival_time=base_date + timedelta(days=2, hours=7),
        initial_mileage=Decimal('20000.0'),
        final_mileage=Decimal('20180.0')
    )
    # Итого у Сидорова: 180 км

    # --- Кузнецов ---
    # Рейс 1: 90 км
    Waybill.objects.create(
        driver=drv_kuznetsov_kia,
        departure_time=base_date + timedelta(days=4),
        arrival_time=base_date + timedelta(days=4, hours=2),
        initial_mileage=Decimal('30000.0'),
        final_mileage=Decimal('30090.0')
    )
    # Итого у Кузнецова: 90 км

    # =========================================================================
    # ИТОГОВАЯ ПРОВЕРКА
    # =========================================================================
    print("\n" + "=" * 60)
    print("✅ БАЗА ДАННЫХ УСПЕШНО НАПОЛНЕНА!")
    print("=" * 60)

    print("\n📊 СТАТИСТИКА ПО ВОДИТЕЛЯМ (для графика пробега):")
    for emp in Employee.objects.all():
        total_m = sum(
            wb.mileage for wb in Waybill.objects.filter(driver__employee=emp)
        )
        print(f"   {emp.fullname}: {total_m} км")

    print("\n📊 СТАТИСТИКА ПО АВТОМОБИЛЯМ (для графика расхода):")
    for auto in Automobile.objects.all():
        total_f = sum(
            wb.fuel_consumption for wb in Waybill.objects.filter(driver__automobile=auto)
        )
        print(f"   {auto.brand} ({auto.license_plate}): {total_f:.2f} л")

    print("\n💡 Проверка требований задания:")
    print("   ✔️ У Иванова 2 автомобиля (Toyota и BMW)")
    print("   ✔️ У Toyota 2 водителя (Иванов и Петров)")
    print("   ✔️ У Иванова самый большой пробег (450 км)")
    print("   ✔️ Расход Toyota суммируется от обоих водителей")
    print("\n🌐 Теперь запустите сервер: python manage.py runserver")
    print("   И откройте в браузере: http://127.0.0.1:8000/")
    print("=" * 60)


if __name__ == '__main__':
    seed_database()
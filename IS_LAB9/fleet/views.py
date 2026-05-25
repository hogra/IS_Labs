from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from decimal import Decimal
from .models import Employee, Automobile, Driver, Waybill
from .forms import EmployeeForm, AutomobileForm, DriverForm, WaybillForm


def dashboard(request):
    """
    Главная панель управления со статистикой, графиками
    и формами добавления записей (CRUD) на одной странице.
    """
    # Загружаем списки для вывода в справочники
    employees = Employee.objects.all()
    automobiles = Automobile.objects.all()
    drivers = Driver.objects.all().select_related('employee', 'automobile')
    waybills = Waybill.objects.all().select_related('driver__employee', 'driver__automobile')

    # Инициализируем пустые формы
    emp_form = EmployeeForm()
    auto_form = AutomobileForm()
    drv_form = DriverForm()
    wb_form = WaybillForm()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_employee':
            form = EmployeeForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Сотрудник успешно добавлен!")
                return redirect('dashboard')

        elif action == 'add_automobile':
            form = AutomobileForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Автомобиль успешно добавлен в базу!")
                return redirect('dashboard')

        elif action == 'add_driver':
            form = DriverForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Водитель успешно закреплен за авто!")
                return redirect('dashboard')

        elif action == 'add_waybill':
            form = WaybillForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Путевой лист успешно проведен!")
                return redirect('dashboard')
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"Ошибка в поле '{field}': {error}")

    total_mileage = sum(wb.mileage for wb in waybills)
    total_fuel = sum(wb.fuel_consumption for wb in waybills)
    total_co2 = sum(wb.co2_emission for wb in waybills)
    total_waybills = waybills.count()

    driver_stats = []
    for emp in employees:
        emp_waybills = [wb for wb in waybills if wb.driver.employee_id == emp.id]
        total_m = sum(wb.mileage for wb in emp_waybills)
        driver_stats.append({
            'name': emp.fullname,
            'mileage': float(total_m)
        })

    # Средний пробег по всем водителям (для горизонтальной красной линии)
    mileages = [d['mileage'] for d in driver_stats]
    avg_mileage = sum(mileages) / len(mileages) if mileages else 0.0

    car_stats = []
    for auto in automobiles:
        auto_waybills = [wb for wb in waybills if wb.driver.automobile_id == auto.id]
        total_f = sum(wb.fuel_consumption for wb in auto_waybills)
        car_stats.append({
            'brand': f"{auto.brand} ({auto.license_plate})",
            'fuel': float(total_f)
        })

    # Средний расход топлива (для горизонтальной красной линии)
    fuels = [c['fuel'] for c in car_stats]
    avg_fuel = sum(fuels) / len(fuels) if fuels else 0.0

    context = {
        'employees': employees,
        'automobiles': automobiles,
        'drivers': drivers,
        'waybills': waybills,

        # Общая статистика
        'total_mileage': total_mileage,
        'total_fuel': total_fuel,
        'total_co2': total_co2,
        'total_waybills': total_waybills,

        # Формы
        'emp_form': emp_form,
        'auto_form': auto_form,
        'drv_form': drv_form,
        'wb_form': wb_form,

        # Сведения для построения графиков
        'driver_stats': driver_stats,
        'avg_mileage': avg_mileage,
        'car_stats': car_stats,
        'avg_fuel': avg_fuel,
    }
    return render(request, 'dashboard.html', context)


def delete_waybill(request, pk):
    """Удаление путевого листа"""
    wb = get_object_or_404(Waybill, pk=pk)
    wb.delete()
    messages.info(request, "Путевой лист удален.")
    return redirect('dashboard')


def delete_driver(request, pk):
    """Удаление связки водитель-автомобиль"""
    drv = get_object_or_404(Driver, pk=pk)
    drv.delete()
    messages.info(request, "Назначение водителя аннулировано.")
    return redirect('dashboard')
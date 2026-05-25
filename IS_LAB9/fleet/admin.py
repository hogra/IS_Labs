from django.contrib import admin
from .models import Employee, Automobile, Driver, Waybill

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('id', 'fullname')
    search_fields = ('fullname',)


@admin.register(Automobile)
class AutomobileAdmin(admin.ModelAdmin):
    list_display = ('id', 'brand', 'license_plate', 'year', 'fuel_rate')
    search_fields = ('brand', 'license_plate')
    list_filter = ('year',)


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('id', 'employee', 'automobile')
    list_filter = ('automobile', 'employee')


@admin.register(Waybill)
class WaybillAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'get_employee_name',
        'get_automobile_brand',
        'departure_time',
        'arrival_time',
        'initial_mileage',
        'final_mileage',
        'get_mileage_calc',
        'get_fuel_calc'
    )
    list_filter = ('driver__automobile', 'driver__employee', 'departure_time')

    def get_employee_name(self, obj):
        return obj.driver.employee.fullname
    get_employee_name.short_description = "Водитель"

    def get_automobile_brand(self, obj):
        return obj.driver.automobile.brand
    get_automobile_brand.short_description = "Автомобиль"

    def get_mileage_calc(self, obj):
        return f"{obj.mileage} км"
    get_mileage_calc.short_description = "Пробег"

    def get_fuel_calc(self, obj):
        return f"{obj.fuel_consumption:.2f} л"
    get_fuel_calc.short_description = "Расход ГСМ"
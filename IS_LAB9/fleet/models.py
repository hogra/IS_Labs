from django.db import models
from django.core.exceptions import ValidationError
from decimal import Decimal


class Employee(models.Model):
    fullname = models.CharField(
        max_length=255,
        verbose_name="ФИО сотрудника",
        help_text="Введите полное имя сотрудника"
    )

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ['fullname']

    def __str__(self):
        return self.fullname


class Automobile(models.Model):
    brand = models.CharField(
        max_length=100,
        verbose_name="Марка автомобиля"
    )
    license_plate = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Гос. номер"
    )
    year = models.PositiveIntegerField(
        verbose_name="Год выпуска"
    )
    fuel_rate = models.DecimalField(
        max_digits=5,
        decimal_places=3,
        verbose_name="Норма расхода (литров на 1 км)",
        help_text="Например: 0.080 для расхода в 8 литров на 100 км"
    )

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
        ordering = ['brand']

    def __str__(self):
        return f"{self.brand} ({self.license_plate})"


class Driver(models.Model):
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        verbose_name="Сотрудник",
        related_name="drivers"
    )
    automobile = models.ForeignKey(
        Automobile,
        on_delete=models.CASCADE,
        verbose_name="Автомобиль",
        related_name="drivers"
    )

    class Meta:
        verbose_name = "Водитель"
        verbose_name_plural = "Водители"
        unique_together = ('employee', 'automobile')

    def __str__(self):
        return f"{self.employee.fullname} — {self.automobile.brand}"


class Waybill(models.Model):
    driver = models.ForeignKey(
        Driver,
        on_delete=models.CASCADE,
        verbose_name="Водитель и закрепленное авто",
        related_name="waybills"
    )
    departure_time = models.DateTimeField(
        verbose_name="Время выезда"
    )
    arrival_time = models.DateTimeField(
        verbose_name="Время заезда"
    )
    initial_mileage = models.DecimalField(
        max_digits=10,
        decimal_places=1,
        verbose_name="Начальный километраж"
    )
    final_mileage = models.DecimalField(
        max_digits=10,
        decimal_places=1,
        verbose_name="Конечный километраж"
    )

    class Meta:
        verbose_name = "Путевой лист"
        verbose_name_plural = "Путевые листы"
        ordering = ['-departure_time']

    @property
    def mileage(self):
        """Вычисляет пробег за рейс как разницу между километражами"""
        if self.final_mileage is not None and self.initial_mileage is not None:
            diff = self.final_mileage - self.initial_mileage
            return max(Decimal('0.0'), diff)
        return Decimal('0.0')

    @property
    def fuel_consumption(self):
        """Вычисляет расход топлива: пробег * норму расхода автомобиля"""
        if self.driver and self.driver.automobile:
            return self.mileage * self.driver.automobile.fuel_rate
        return Decimal('0.0')

    @property
    def co2_emission(self):
        """Дополнительное требование: Подсчет экологического углеродного следа (CO2)"""
        # В среднем 2.31 кг CO2 выделяется на 1 литр сгоревшего бензина/дизеля
        return self.fuel_consumption * Decimal('2.31')

    def clean(self):
        """Проверка логической корректности введенных данных"""
        super().clean()

        # Проверка километража
        if self.final_mileage is not None and self.initial_mileage is not None:
            if self.final_mileage < self.initial_mileage:
                raise ValidationError({
                    'final_mileage': "Конечный километраж не может быть меньше начального!"
                })

        # Проверка временных интервалов
        if self.departure_time and self.arrival_time:
            if self.arrival_time <= self.departure_time:
                raise ValidationError({
                    'arrival_time': "Время заезда должно быть позже времени выезда!"
                })

    def save(self, *args, **kwargs):
        # Вызываем полную валидацию перед записью в БД
        self.full_clean()
        super().save(*args, **kwargs)
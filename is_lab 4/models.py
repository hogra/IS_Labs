from django.db import models

class Employee(models.Model):
    # Модель сотрудника фирмы
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    first_name = models.CharField(max_length=150, verbose_name="Имя, отчество")
    position = models.CharField(max_length=100, verbose_name="Должность")
    address = models.CharField(max_length=255, verbose_name="Адрес")
    personal_phone = models.CharField(max_length=20, verbose_name="Личный телефон")
    work_phone = models.CharField(max_length=20, verbose_name="Рабочий телефон")

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        app_label = 'employees_app'

    def __str__(self):
        return f"{self.last_name} {self.first_name}"
from django.db import models

# Вариант 1: Таблица "Материалы"
class Material(models.Model):
    code = models.CharField("Код", max_length=50, unique=True)
    name = models.CharField("Наименование", max_length=255)
    accounting_account = models.CharField("Счет учета", max_length=50)

    class Meta:
        verbose_name = "Материал"
        verbose_name_plural = "Материалы"

    def __str__(self):
        return f"{self.code} - {self.name}"
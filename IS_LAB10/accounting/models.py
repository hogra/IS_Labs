from django.db import models


class Product(models.Model):
    name = models.CharField("Наименование товара", max_length=200)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self):
        return self.name


class Warehouse(models.Model):
    name = models.CharField("Название склада", max_length=100)

    class Meta:
        verbose_name = "Склад"
        verbose_name_plural = "Склады"

    def __str__(self):
        return self.name


class GoodsMovement(models.Model):
    date = models.DateField("Дата")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Товар")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name="Склад")
    quantity = models.DecimalField("Количество", max_digits=10, decimal_places=2,
                                   help_text="Положительное - приход, отрицательное - расход")
    total_cost = models.DecimalField("Сумма", max_digits=12, decimal_places=2,
                                     help_text="Положительная - приход, отрицательная - расход")

    class Meta:
        verbose_name = "Движение товара"
        verbose_name_plural = "Движения товаров"


class Employee(models.Model):
    name = models.CharField("ФИО Сотрудника", max_length=200)

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"

    def __str__(self):
        return self.name


class AdvanceMovement(models.Model):
    """Движение подотчетных средств. Выдача (+), Возврат/Траты (-)"""
    date = models.DateField("Дата")
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name="Сотрудник")
    amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2,
                                 help_text="Положительная - выдано, отрицательная - возвращено/потрачено")

    class Meta:
        verbose_name = "Движение подотчетных средств"
        verbose_name_plural = "Движения подотчетных средств"


class ExpenseCategory(models.Model):
    name = models.CharField("Статья издержек", max_length=200)

    class Meta:
        verbose_name = "Статья издержек"
        verbose_name_plural = "Статьи издержек"

    def __str__(self):
        return self.name


class Expense(models.Model):
    """Факт издержек (только расход, поэтому всегда положительное число)"""
    date = models.DateField("Дата")
    category = models.ForeignKey(ExpenseCategory, on_delete=models.CASCADE, verbose_name="Статья издержек")
    amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Издержка"
        verbose_name_plural = "Издержки"
from django.contrib import admin
from .models import (Product, Warehouse, GoodsMovement,
                     Employee, AdvanceMovement,
                     ExpenseCategory, Expense)

admin.site.register(Product)
admin.site.register(Warehouse)
admin.site.register(GoodsMovement)
admin.site.register(Employee)
admin.site.register(AdvanceMovement)
admin.site.register(ExpenseCategory)
admin.site.register(Expense)
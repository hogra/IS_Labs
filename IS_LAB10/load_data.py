from django.core.management.base import BaseCommand
from accounting.models import (
    Product, Warehouse, GoodsMovement,
    Employee, AdvanceMovement,
    ExpenseCategory, Expense
)
from datetime import date
from decimal import Decimal


class Command(BaseCommand):
    help = 'Заполнение тестовых данных через Django ORM'

    def handle(self, *args, **options):
        self.stdout.write('Начинаю заполнение тестовых данных...')

        # Очистка старых данных
        self.stdout.write('Очистка старых данных...')
        GoodsMovement.objects.all().delete()
        AdvanceMovement.objects.all().delete()
        Expense.objects.all().delete()
        Product.objects.all().delete()
        Warehouse.objects.all().delete()
        Employee.objects.all().delete()
        ExpenseCategory.objects.all().delete()

        # ================= СПРАВОЧНИКИ =================
        self.stdout.write('Создание справочников...')

        # Товары
        products_data = [
            'Ноутбук Lenovo ThinkPad',
            'Монитор Dell 27"',
            'Клавиатура Logitech',
            'Мышь беспроводная',
            'Кабель HDMI 2м',
            'Бумага офисная А4',
            'Картридж HP LaserJet',
        ]
        products = {name: Product.objects.create(name=name) for name in products_data}

        # Склады
        warehouses_data = ['Центральный склад', 'Склад офиса №1', 'Склад магазина']
        warehouses = {name: Warehouse.objects.create(name=name) for name in warehouses_data}

        # Сотрудники
        employees_data = [
            'Иванов Иван Иванович',
            'Петрова Мария Сергеевна',
            'Сидоров Алексей Павлович',
            'Козлова Елена Дмитриевна',
            'Николаев Дмитрий Андреевич',
        ]
        employees = {name: Employee.objects.create(name=name) for name in employees_data}

        # Статьи издержек
        categories_data = [
            'Аренда помещения',
            'Заработная плата',
            'Коммунальные услуги',
            'Канцтовары',
            'Транспортные расходы',
            'Реклама и маркетинг',
            'Связь и интернет',
        ]
        categories = {name: ExpenseCategory.objects.create(name=name) for name in categories_data}

        # ================= ДВИЖЕНИЯ ТОВАРОВ =================
        self.stdout.write('Создание движений товаров...')

        goods_movements = [
            # Приход на Центральный склад
            (date(2026, 4, 1), products['Ноутбук Lenovo ThinkPad'], warehouses['Центральный склад'], 10, 850000),
            (date(2026, 4, 2), products['Монитор Dell 27"'], warehouses['Центральный склад'], 15, 375000),
            (date(2026, 4, 3), products['Клавиатура Logitech'], warehouses['Центральный склад'], 30, 75000),
            (date(2026, 4, 3), products['Мышь беспроводная'], warehouses['Центральный склад'], 50, 50000),
            (date(2026, 4, 5), products['Кабель HDMI 2м'], warehouses['Центральный склад'], 100, 30000),
            (date(2026, 4, 10), products['Бумага офисная А4'], warehouses['Центральный склад'], 200, 60000),
            (date(2026, 4, 15), products['Картридж HP LaserJet'], warehouses['Центральный склад'], 20, 120000),

            # Перемещение/расход
            (date(2026, 4, 12), products['Ноутбук Lenovo ThinkPad'], warehouses['Центральный склад'], -3, -255000),
            (date(2026, 4, 12), products['Монитор Dell 27"'], warehouses['Центральный склад'], -5, -125000),
            (date(2026, 4, 12), products['Клавиатура Logitech'], warehouses['Центральный склад'], -10, -25000),
            (date(2026, 4, 12), products['Мышь беспроводная'], warehouses['Центральный склад'], -15, -15000),

            # Приход в офис
            (date(2026, 4, 12), products['Ноутбук Lenovo ThinkPad'], warehouses['Склад офиса №1'], 3, 255000),
            (date(2026, 4, 12), products['Монитор Dell 27"'], warehouses['Склад офиса №1'], 5, 125000),
            (date(2026, 4, 12), products['Клавиатура Logitech'], warehouses['Склад офиса №1'], 10, 25000),
            (date(2026, 4, 12), products['Мышь беспроводная'], warehouses['Склад офиса №1'], 15, 15000),

            # Расход из офиса
            (date(2026, 4, 20), products['Бумага офисная А4'], warehouses['Склад офиса №1'], 20, 6000),
            (date(2026, 4, 25), products['Бумага офисная А4'], warehouses['Склад офиса №1'], -5, -1500),
            (date(2026, 5, 1), products['Картридж HP LaserJet'], warehouses['Склад офиса №1'], 5, 30000),
            (date(2026, 5, 10), products['Картридж HP LaserJet'], warehouses['Склад офиса №1'], -2, -12000),
            (date(2026, 5, 15), products['Клавиатура Logitech'], warehouses['Склад офиса №1'], -2, -5000),
            (date(2026, 5, 20), products['Мышь беспроводная'], warehouses['Склад офиса №1'], -3, -3000),

            # Склад магазина
            (date(2026, 5, 5), products['Кабель HDMI 2м'], warehouses['Склад магазина'], 50, 15000),
            (date(2026, 5, 12), products['Кабель HDMI 2м'], warehouses['Склад магазина'], -10, -3000),
            (date(2026, 5, 18), products['Мышь беспроводная'], warehouses['Склад магазина'], 20, 20000),
            (date(2026, 5, 22), products['Мышь беспроводная'], warehouses['Склад магазина'], -8, -8000),

            # Движения именно 23 мая (чтобы отчет на 23.05 был не пустым)
            (date(2026, 5, 23), products['Ноутбук Lenovo ThinkPad'], warehouses['Центральный склад'], 5, 425000),
            (date(2026, 5, 23), products['Бумага офисная А4'], warehouses['Центральный склад'], -10, -3000),
        ]

        movements_to_create = [
            GoodsMovement(
                date=d, product=p, warehouse=w,
                quantity=Decimal(str(q)), total_cost=Decimal(str(c))
            )
            for d, p, w, q, c in goods_movements
        ]
        GoodsMovement.objects.bulk_create(movements_to_create)

        # ================= ПОДОТЧЕТНЫЕ СРЕДСТВА =================
        self.stdout.write('Создание движений подотчетных средств...')

        advance_movements = [
            # Иванов
            (date(2026, 4, 1), employees['Иванов Иван Иванович'], 50000),
            (date(2026, 4, 10), employees['Иванов Иван Иванович'], -15000),
            (date(2026, 4, 20), employees['Иванов Иван Иванович'], -5000),
            (date(2026, 5, 5), employees['Иванов Иван Иванович'], 30000),

            # Петрова
            (date(2026, 4, 5), employees['Петрова Мария Сергеевна'], 100000),
            (date(2026, 4, 15), employees['Петрова Мария Сергеевна'], -75000),
            (date(2026, 4, 25), employees['Петрова Мария Сергеевна'], -10000),
            (date(2026, 5, 10), employees['Петрова Мария Сергеевна'], -5000),

            # Сидоров
            (date(2026, 4, 12), employees['Сидоров Алексей Павлович'], 25000),
            (date(2026, 4, 18), employees['Сидоров Алексей Павлович'], -25000),
            (date(2026, 5, 1), employees['Сидоров Алексей Павлович'], 40000),
            (date(2026, 5, 15), employees['Сидоров Алексей Павлович'], -12000),

            # Козлова
            (date(2026, 5, 1), employees['Козлова Елена Дмитриевна'], 80000),
            (date(2026, 5, 12), employees['Козлова Елена Дмитриевна'], -35000),
            (date(2026, 5, 18), employees['Козлова Елена Дмитриевна'], -20000),

            # Николаев (вернул всё)
            (date(2026, 4, 20), employees['Николаев Дмитрий Андреевич'], 15000),
            (date(2026, 4, 28), employees['Николаев Дмитрий Андреевич'], -15000),

            # Движение 23 мая
            (date(2026, 5, 23), employees['Иванов Иван Иванович'], 10000),
            (date(2026, 5, 23), employees['Козлова Елена Дмитриевна'], -5000),
        ]

        advances_to_create = [
            AdvanceMovement(date=d, employee=e, amount=Decimal(str(a)))
            for d, e, a in advance_movements
        ]
        AdvanceMovement.objects.bulk_create(advances_to_create)

        # ================= ИЗДЕРЖКИ =================
        self.stdout.write('Создание издержек...')

        expenses = [
            # Апрель 2026
            (date(2026, 4, 1), categories['Аренда помещения'], 150000),
            (date(2026, 4, 5), categories['Коммунальные услуги'], 25000),
            (date(2026, 4, 10), categories['Заработная плата'], 450000),
            (date(2026, 4, 10), categories['Канцтовары'], 8500),
            (date(2026, 4, 12), categories['Транспортные расходы'], 12000),
            (date(2026, 4, 15), categories['Связь и интернет'], 5500),
            (date(2026, 4, 18), categories['Реклама и маркетинг'], 35000),
            (date(2026, 4, 22), categories['Канцтовары'], 3200),
            (date(2026, 4, 25), categories['Транспортные расходы'], 8500),
            (date(2026, 4, 28), categories['Реклама и маркетинг'], 20000),

            # Май 2026
            (date(2026, 5, 1), categories['Аренда помещения'], 150000),
            (date(2026, 5, 5), categories['Коммунальные услуги'], 22000),
            (date(2026, 5, 10), categories['Заработная плата'], 475000),
            (date(2026, 5, 10), categories['Канцтовары'], 5400),
            (date(2026, 5, 14), categories['Транспортные расходы'], 15000),
            (date(2026, 5, 15), categories['Связь и интернет'], 5500),
            (date(2026, 5, 18), categories['Реклама и маркетинг'], 45000),
            (date(2026, 5, 20), categories['Транспортные расходы'], 9200),
            (date(2026, 5, 22), categories['Канцтовары'], 4100),

            # Издержки 23 мая
            (date(2026, 5, 23), categories['Транспортные расходы'], 7500),
            (date(2026, 5, 23), categories['Канцтовары'], 2800),
        ]

        expenses_to_create = [
            Expense(date=d, category=c, amount=Decimal(str(a)))
            for d, c, a in expenses
        ]
        Expense.objects.bulk_create(expenses_to_create)

        # ================= ИТОГИ =================
        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Данные успешно загружены!'
        ))
        self.stdout.write(f'   Товаров: {Product.objects.count()}')
        self.stdout.write(f'   Складов: {Warehouse.objects.count()}')
        self.stdout.write(f'   Движений товаров: {GoodsMovement.objects.count()}')
        self.stdout.write(f'   Сотрудников: {Employee.objects.count()}')
        self.stdout.write(f'   Движений подотчетных: {AdvanceMovement.objects.count()}')
        self.stdout.write(f'   Статей издержек: {ExpenseCategory.objects.count()}')
        self.stdout.write(f'   Издержек: {Expense.objects.count()}')
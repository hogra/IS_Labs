import os
import sys
import json
from decimal import Decimal
from django.conf import settings
from django.core.management import execute_from_command_line
from django.urls import path
from django.http import JsonResponse, HttpResponse
from django.db import models, connection
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

# КОНФИГУРАЦИЯ
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY='lab-secret-key-12345',
        ROOT_URLCONF=__name__,
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
            }
        },
        INSTALLED_APPS=['__main__'],
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [BASE_DIR],
        }],
    )

import django

django.setup()


# МОДЕЛИ ДАННЫХ
class Client(models.Model):
    name = models.CharField(max_length=255, unique=True)
    total_purchases = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    current_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    credit_limit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    current_debt = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    comment = models.TextField(blank=True)

    class Meta:
        app_label = '__main__'
        db_table = 'clients_table'

    @property
    def remaining_credit(self):
        return self.credit_limit - self.current_debt


class Product(models.Model):
    name = models.CharField(max_length=255, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)

    class Meta:
        app_label = '__main__'
        db_table = 'products_table'


class Order(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(max_length=50, default='credit')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = '__main__'
        db_table = 'orders_table'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_inbound = models.BooleanField(default=False)  # True = приняли от клиента, False = выдали

    class Meta:
        app_label = '__main__'
        db_table = 'order_items_table'


# ВЬЮВЫ
def index_view(request):
    return render(request, 'index.html')


def serve_static(request, filename):
    file_path = os.path.join(BASE_DIR, filename)
    content_type = "text/plain"
    if filename.endswith(".css"):
        content_type = "text/css"
    elif filename.endswith(".js"):
        content_type = "application/javascript"

    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return HttpResponse(f.read(), content_type=content_type)
    else:
        return HttpResponse(status=404)


def api_search_client(request):
    query = request.GET.get('q', '').strip()
    clients = Client.objects.filter(name__icontains=query)
    if clients.exists():
        c = clients.first()
        return JsonResponse({
            'found': True, 'name': c.name, 'total_purchases': str(c.total_purchases),
            'current_balance': str(c.current_balance), 'credit_limit': str(c.credit_limit),
            'current_debt': str(c.current_debt), 'remaining_credit': str(c.remaining_credit),
            'comment': c.comment
        })
    return JsonResponse({'found': False})


def api_products(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.filter(name__icontains=query) if query else Product.objects.all()
    data = [{'id': p.id, 'name': p.name, 'price': str(p.price), 'stock': p.stock} for p in products]
    return JsonResponse({'products': data})


@csrf_exempt
def api_checkout(request):
    """Сложная API оформления заказа с поддержкой 5 видов операций"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            client = Client.objects.get(name=data['client_name'])
            t_type = data.get('transaction_type', 'credit')
            items_out = data.get('items_out', [])
            items_in = data.get('items_in', [])

            total_out = sum(Decimal(str(item['price'])) * item['qty'] for item in items_out)
            total_in = sum(Decimal(str(item['price'])) * item['qty'] for item in items_in)

            # ВАЛИДАЦИЯ
            if t_type == 'cashless' and total_out > client.current_balance:
                return JsonResponse({'success': False, 'error': 'Недостаточно средств на текущем счете!'})
            if t_type == 'credit' and total_out > (client.current_balance + client.remaining_credit):
                return JsonResponse({'success': False, 'error': 'Превышен лимит средств (счет + остаток кредита)!'})
            if t_type == 'barter' and total_out != total_in:
                return JsonResponse(
                    {'success': False, 'error': 'При бартере сумма отдаваемых и получаемых товаров должна быть равна!'})
            if t_type == 'offset' and total_in > client.current_debt:
                return JsonResponse({'success': False, 'error': 'Сумма взаимозачета превышает долг клиента!'})

            # ОБРАБОТКА ТОВАРОВ
            # Продаем
            for item in items_out:
                product = Product.objects.get(id=item['id'])
                if product.stock < item['qty']:
                    return JsonResponse({'success': False, 'error': f'Товара {product.name} недостаточно на складе!'})
                product.stock -= item['qty']
                product.save()

            # Принимаем
            for item in items_in:
                product = Product.objects.get(id=item['id'])
                product.stock += item['qty']
                product.save()

            # ОБРАБОТКА СЧЕТОВ КЛИЕНТА
            if t_type == 'cash':
                client.total_purchases += total_out

            elif t_type == 'cashless':
                client.total_purchases += total_out
                client.current_balance -= total_out

            elif t_type == 'credit':
                client.total_purchases += total_out
                if client.current_balance >= total_out:
                    client.current_balance -= total_out
                else:
                    rem_cost = total_out - client.current_balance
                    client.current_balance = Decimal('0.00')
                    client.current_debt += rem_cost

            elif t_type == 'offset':
                client.current_debt -= total_in

            client.save()

            # СОХРАНЕНИЕ ИСТОРИИ ЗАКАЗА
            order = Order.objects.create(client=client, total_amount=total_out, transaction_type=t_type)

            for item in items_out:
                p = Product.objects.get(id=item['id'])
                OrderItem.objects.create(order=order, product=p, quantity=item['qty'], price=item['price'],
                                         is_inbound=False)

            for item in items_in:
                p = Product.objects.get(id=item['id'])
                OrderItem.objects.create(order=order, product=p, quantity=item['qty'], price=item['price'],
                                         is_inbound=True)

            return JsonResponse(
                {'success': True, 'order_id': order.id, 'total_out': str(total_out), 'total_in': str(total_in)})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Неверный метод'})


# УРЛЫ
urlpatterns = [
    path('', index_view),
    path('static/<str:filename>', serve_static),
    path('api/search/', api_search_client),
    path('api/products/', api_products),
    path('api/checkout/', api_checkout),
]


# ИНИЦИАЛИЗАЦИЯ
def setup_database():
    with connection.schema_editor() as schema_editor:
        for model in [Client, Product, Order, OrderItem]:
            if model._meta.db_table not in connection.introspection.table_names():
                schema_editor.create_model(model)

    # если они не существуют
    with connection.cursor() as cursor:
        try:
            cursor.execute("ALTER TABLE orders_table ADD COLUMN transaction_type VARCHAR(50) DEFAULT 'credit'")
        except Exception:
            pass
        try:
            cursor.execute("ALTER TABLE order_items_table ADD COLUMN is_inbound BOOLEAN DEFAULT 0")
        except Exception:
            pass

    if not Client.objects.exists():
        Client.objects.create(name="Иванов Иван Иванович", total_purchases=150000, current_balance=5000,
                              credit_limit=50000, current_debt=46000, comment="Долг близок к пределу.")
        Client.objects.create(name="Петров Петр Сергеевич", total_purchases=20000, current_balance=15000,
                              credit_limit=10000, current_debt=0, comment="Надежный.")

    if not Product.objects.exists():
        Product.objects.create(name="Ноутбук Dell", price=120000, stock=5)
        Product.objects.create(name="Мышь", price=2500, stock=50)
        Product.objects.create(name="Клавиатура", price=8000, stock=0)


if __name__ == '__main__':
    setup_database()
    if len(sys.argv) == 1:
        sys.argv.extend(['runserver', '--noreload'])
    execute_from_command_line(sys.argv)
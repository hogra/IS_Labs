from django.shortcuts import render
from django.db.models import Sum
from django.utils import timezone
from .models import GoodsMovement, AdvanceMovement, Expense
from .forms import DateForm, PeriodForm


def home(request):
    return render(request, 'accounting/home.html')


# --- Отчет 1: Остатки товаров ---
def goods_balance_report(request):
    form = DateForm(request.GET or None, initial={'target_date': timezone.now().date()})
    report_data = []
    grand_total_qty = 0
    grand_total_cost = 0
    target_date = None

    if form.is_valid():
        target_date = form.cleaned_data['target_date']
        # Агрегация: группируем по товару, суммируем количество и стоимость до указанной даты включительно
        report_data = GoodsMovement.objects.filter(date__lte=target_date).values(
            'product__name'
        ).annotate(
            total_qty=Sum('quantity'),
            total_cost=Sum('total_cost')
        ).filter(total_qty__gt=0).order_by('product__name')  # Убираем товары с нулевым остатком

        # Подсчет общих итогов
        for row in report_data:
            grand_total_qty += row['total_qty']
            grand_total_cost += row['total_cost']

    context = {
        'form': form,
        'report_data': report_data,
        'grand_total_qty': grand_total_qty,
        'grand_total_cost': grand_total_cost,
        'target_date': target_date
    }
    return render(request, 'accounting/report_goods.html', context)


# --- Отчет 2: Подотчетники ---
def advance_holders_report(request):
    form = DateForm(request.GET or None, initial={'target_date': timezone.now().date()})
    report_data = []
    grand_total = 0
    target_date = None

    if form.is_valid():
        target_date = form.cleaned_data['target_date']
        # Агрегация: группируем по сотруднику, суммируем движения до указанной даты
        report_data = AdvanceMovement.objects.filter(date__lte=target_date).values(
            'employee__name'
        ).annotate(
            total_balance=Sum('amount')
        ).filter(total_balance__gt=0).order_by('employee__name')  # Убираем тех, у кого 0

        for row in report_data:
            grand_total += row['total_balance']

    context = {
        'form': form,
        'report_data': report_data,
        'grand_total': grand_total,
        'target_date': target_date
    }
    return render(request, 'accounting/report_advances.html', context)


# --- Отчет 3: Издержки организации ---
def expenses_report(request):
    form = PeriodForm(request.GET or None, initial={
        'start_date': timezone.now().date().replace(day=1),  # С начала месяца
        'end_date': timezone.now().date()
    })
    report_data = []
    grand_total = 0

    if form.is_valid():
        start_date = form.cleaned_data['start_date']
        end_date = form.cleaned_data['end_date']

        # Агрегация: группируем по статье, суммируем за период
        report_data = Expense.objects.filter(
            date__gte=start_date, date__lte=end_date
        ).values(
            'category__name'
        ).annotate(
            total_amount=Sum('amount')
        ).order_by('-total_amount')  # Сортировка по убыванию суммы

        for row in report_data:
            grand_total += row['total_amount']

    context = {
        'form': form,
        'report_data': report_data,
        'grand_total': grand_total,
    }
    return render(request, 'accounting/report_expenses.html', context)
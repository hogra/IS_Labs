import sys
import os
import io
import base64
import numpy as np
import matplotlib

# для отрисовки в буфер
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from django.conf import settings
from django.core.management import execute_from_command_line
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import path
from django.template import loader

# для поиска шаблона index.html
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# КОНФИГУРАЦИЯ DJANGO
if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY='lab2_secret_key',
        ROOT_URLCONF=__name__,
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [BASE_DIR],
            'APP_DIRS': False,
        }],
    )


# ОБРАБОТКА ДАННЫХ
class DataProcessor:
    @staticmethod
    def filter_data(data, method, value):
        if not data: return []
        arr = np.array(data)
        if method == 'greater':
            result = arr[arr > value]
        elif method == 'less':
            result = arr[arr < value]
        elif method == 'multiple':
            result = arr[arr % value == 0]
        else:
            result = arr
        return result.tolist()

    @staticmethod
    def get_statistics(data):
        return np.mean(data) if len(data) > 0 else 0


# СИСТЕМА ОПОВЕЩЕНИЙ
class AlertSystem:
    @staticmethod
    def check_warning(current, previous, n2_percent):
        if previous is None or previous == 0: return False
        change = abs(current - previous) / previous * 100
        return change > n2_percent

    @staticmethod
    def is_out_of_bounds(value, min_limit, max_limit):
        return value < min_limit or value > max_limit


# ДАННЫЕ СЕССИИ
N1, N2 = 10, 20
LIMITS = (20, 80)
SESSION_DATA = [50, 55, 48, 52, 60, 58]


# ВИЗУАЛИЗАЦИЯ
def get_plot_base64():
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()
    return base64.b64encode(buf.getvalue()).decode('utf-8')


# ВЬЮВ
def index(request):
    global SESSION_DATA

    new_val_str = request.GET.get('new_val')
    if new_val_str:
        try:
            val = int(new_val_str)
            SESSION_DATA.append(val)
            if len(SESSION_DATA) > N1 + 1:
                SESSION_DATA.pop(0)
        except ValueError:
            pass

    f_method = request.GET.get('method', 'greater')
    f_value = int(request.GET.get('value', 40))

    current_val = SESSION_DATA[-1]
    prev_val = SESSION_DATA[-2] if len(SESSION_DATA) > 1 else None

    selected_values = DataProcessor.filter_data(SESSION_DATA, f_method, f_value)
    avg_selected = DataProcessor.get_statistics(selected_values)
    is_warning = AlertSystem.check_warning(current_val, prev_val, N2)
    is_alarm = AlertSystem.is_out_of_bounds(current_val, LIMITS[0], LIMITS[1])

    plt.figure(figsize=(7, 3))
    plt.plot(SESSION_DATA, marker='s', color='#1a73e8', label='История')
    plt.axhline(y=LIMITS[0], color='red', alpha=0.2, linestyle='--')
    plt.axhline(y=LIMITS[1], color='red', alpha=0.2, linestyle='--')
    plt.title("Мониторинг")
    plt.grid(True, alpha=0.3);
    plt.legend()
    plot_history = get_plot_base64()

    plt.figure(figsize=(7, 3))
    plt.plot(selected_values, marker='o', color='#8e24aa', label='Выборка')
    if selected_values:
        plt.axhline(y=avg_selected, color='red', linewidth=2, label=f'Среднее: {avg_selected:.1f}')
    plt.title("Анализ выборки")
    plt.grid(True, alpha=0.3);
    plt.legend()
    plot_selection = get_plot_base64()

    plt.figure(figsize=(7, 3))
    plt.bar(range(len(selected_values)), selected_values, color='#43a047')
    plt.title("Распределение")
    plot_bar = get_plot_base64()

    context = {
        'current': current_val,
        'prev': prev_val,
        'history': SESSION_DATA,
        'plot_history': plot_history,
        'plot_selection': plot_selection,
        'plot_bar': plot_bar,
        'is_warning': is_warning,
        'is_alarm': is_alarm,
        'n2': N2,
        'method': f_method,
        'val_filter': f_value,
        'limits_str': f"{LIMITS[0]}-{LIMITS[1]}"
    }
    return render(request, 'index.html', context)


urlpatterns = [path('', index)]

if __name__ == "__main__":
    execute_from_command_line([sys.argv[0], "runserver", "8000", "--noreload"])
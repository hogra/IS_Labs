import matplotlib.pyplot as plt
import io
import base64
from django.shortcuts import render
from .processing import DataProcessor
from .alerts import AlertSystem

# Константы
N1 = 10
N2 = 20
LIMITS = (20, 80)

# Данные сессии
session_data = [45, 52, 48, 60, 55, 58, 62, 40, 35, 75]


def get_plot_base64():
    # Конвертация текущего графика Matplotlib в строку base64 для HTML
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()
    return base64.b64encode(buf.getvalue()).decode('utf-8')


def arm_dashboard(request):
    #    Контроллер АРМ, объединяющий визуализацию и логику из разных модулей
    global session_data

    # Параметры фильтрации
    f_method = request.GET.get('method', 'greater')
    f_value = int(request.GET.get('value', 40))

    current_val = session_data[-1]
    prev_val = session_data[-2] if len(session_data) > 1 else None

    selected_values = DataProcessor.filter_data(session_data, f_method, f_value)
    avg_selected = DataProcessor.get_statistics(selected_values)

    is_warning = AlertSystem.check_warning(current_val, prev_val, N2)
    is_alarm = AlertSystem.is_out_of_bounds(current_val, LIMITS[0], LIMITS[1])

    plt.figure(figsize=(8, 4))
    plt.plot(session_data, marker='s', color='#1a73e8', label='История (N1)')
    plt.title(f"Текущий мониторинг: {current_val}")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plot_history = get_plot_base64()

    plt.figure(figsize=(8, 4))
    plt.plot(selected_values, marker='o', color='#8e24aa', label='Выборка')
    if selected_values:
        plt.axhline(y=avg_selected, color='red', linestyle='--', label=f'Среднее ({avg_selected:.1f})')
    plt.title("Аналитическая выборка")
    plt.legend()
    plot_selection = get_plot_base64()

    plt.figure(figsize=(8, 4))
    plt.bar(range(len(selected_values)), selected_values, color='#43a047')
    plt.title("Диаграмма значений выборки")
    plot_bar = get_plot_base64()

    context = {
        'current': current_val,
        'history': session_data,
        'selected': selected_values,
        'plot_history': plot_history,
        'plot_selection': plot_selection,
        'plot_bar': plot_bar,
        'is_warning': is_warning,
        'is_alarm': is_alarm,
        'n2': N2,
        'method': f_method,
        'val': f_value
    }

    return render(request, 'index.html', context)
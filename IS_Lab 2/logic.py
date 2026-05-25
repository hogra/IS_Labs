import numpy as np


class DataProcessor:
    #для статистического анализа

    @staticmethod
    def filter_data(data, method, value):
        # Выборка значений из группы текущих данных
        if not data:
            return []

        arr = np.array(data)
        if method == 'greater':
            result = arr[arr > value]
        elif method == 'less':
            result = arr[arr < value]
        elif method == 'multiple':
            # Проверка на кратность (остаток от деления 0)
            result = arr[arr % value == 0]
        else:
            result = arr

        return result.tolist()

    @staticmethod
    def get_statistics(data):
        # для выборки
        if not data:
            return 0
        return np.mean(data)


class AlertSystem:
    # Модуль анализа нештатных ситуаций.

    @staticmethod
    def check_warning(current, previous, n2_percent):

        # Визуальная и звуковая индикация предупреждения.
        if previous is None or previous == 0:
            return False

        change = abs(current - previous) / previous * 100
        return change > n2_percent

    @staticmethod
    def is_out_of_bounds(value, min_limit, max_limit):

        # Индикация тревоги при выходе из области допустимых значений.

        return value < min_limit or value > max_limit
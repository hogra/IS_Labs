import numpy as np


class DataProcessor:
    # для статистического анализа и фильтрации

    @staticmethod
    def filter_data(data, method, value):
        # Выборка значений из группы текущих данных.
        if not data:
            return []

        arr = np.array(data)
        if method == 'greater':
            result = arr[arr > value]
        elif method == 'less':
            result = arr[arr < value]
        elif method == 'multiple':
            # Проверка на кратность через остаток от деления
            result = arr[arr % value == 0]
        else:
            result = arr

        return result.tolist()

    @staticmethod
    def get_statistics(data):
        #Для выборки
        if not data:
            return 0
        return np.mean(data)
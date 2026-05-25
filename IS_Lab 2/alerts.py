class AlertSystem:
    #     Модуль анализа нештатных ситуаций и контроля параметров.

    @staticmethod
    def check_warning(current, previous, n2_percent):
        # Предупреждение

        if previous is None or previous == 0:
            return False

        change = abs(current - previous) / previous * 100
        return change > n2_percent

    @staticmethod
    def is_out_of_bounds(value, min_limit, max_limit):
        # Тревога
        return value < min_limit or value > max_limit
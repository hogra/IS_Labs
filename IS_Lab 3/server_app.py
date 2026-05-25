import os
import json
import win32com.client
from data_models import FieldType


class ServerProgram:

    def __init__(self):
        self.structure = []
        self.raw_data = []
        self.processed_results = []

    def load_data_from_source(self, filename):
        if not os.path.exists(filename):
            print(f"[Сервер]: Ошибка - файл {filename} не найден")
            return

        with open(filename, 'r', encoding='utf-8') as f:
            package = json.load(f)
            self.structure = package["structure"]
            self.raw_data = package["data"]
        print(f"[Сервер]: Загружена структура ({len(self.structure)} полей) и данные")

    def process_data(self, target_date_str):
        precision = 2
        for f in self.structure:
            if "Температура" in f["name"]:
                precision = f["precision"]

        zone_sums = {}
        zone_counts = {}

        for item in self.raw_data:
            if item["time"].startswith(target_date_str):
                zone = item["zone"]
                val = item["val"]
                zone_sums[zone] = zone_sums.get(zone, 0) + val
                zone_counts[zone] = zone_counts.get(zone, 0) + 1

        self.processed_results = []
        for zone in sorted(zone_sums.keys()):
            avg = round(zone_sums[zone] / zone_counts[zone], precision)
            self.processed_results.append((zone, avg))
        print(f"[Сервер]: Обработка завершена. Найдено зон: {len(self.processed_results)}")

    def transfer_to_excel(self):
        if not self.processed_results:
            print("[Сервер]: Нет данных для передачи")
            return

        try:
            excel = win32com.client.Dispatch("Excel.Application")
            excel.Visible = False

            wb = excel.Workbooks.Add()
            ws = wb.Worksheets(1)
            ws.Name = "Визуализация"

            start_row = 2
            ws.Cells(start_row - 1, 2).Value = "Зона"
            ws.Cells(start_row - 1, 3).Value = "Среднее значение"

            for i, (zone, val) in enumerate(self.processed_results):
                ws.Cells(start_row + i, 2).Value = f"Зона {zone}"
                ws.Cells(start_row + i, 3).Value = val

            data_range = ws.Range(ws.Cells(start_row - 1, 2),
                                  ws.Cells(start_row + len(self.processed_results) - 1, 3))

            # AddChart2(Style, ChartType)
            chart_obj = ws.Shapes.AddChart2(201, 4).Chart
            chart_obj.SetSourceData(Source=data_range)
            chart_obj.ChartTitle.Text = "Динамика температуры по зонам"

            excel.Visible = True
            print("[Сервер]: OLE-передача в Excel завершена успешно")

        except Exception as e:
            print(f"[Сервер]: Ошибка OLE (проверьте, установлен ли Excel): {e}")
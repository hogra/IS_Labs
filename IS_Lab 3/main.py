import os
import sqlite3
from datetime import datetime
import win32com.client

class FieldType:
    STRING = "строка"
    DATE = "дата"
    NUMBER = "число"


class SensorData:

    def __init__(self, sensor_id, location, zone, timestamp, value):
        self.sensor_id = sensor_id
        self.location = location
        self.zone = zone
        self.timestamp = timestamp  # Объект datetime
        self.value = value


class SourceProgram:

    def __init__(self, db_name="system_data.db"):
        self.db_name = db_name
        self.fields = []
        self.data_records = []

    def define_field(self, code, order, name, val_type, precision, will_transfer):
        field = {
            "code": code,
            "order": order,
            "name": name,
            "type": val_type,
            "precision": precision,
            "transfer": will_transfer
        }
        self.fields.append(field)

    def add_record(self, sensor_id, location, zone, timestamp_str, value):
        dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M")
        record = SensorData(sensor_id, location, zone, dt, value)
        self.data_records.append(record)

    def export_to_db(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS data_structure (
                code INTEGER PRIMARY KEY,
                order_num INTEGER,
                name TEXT,
                val_type TEXT,
                precision INTEGER,
                will_transfer INTEGER
            )
        """)

        # Создание таблицы данных
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sensor_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sensor_id INTEGER,
                location TEXT,
                zone INTEGER,
                timestamp TEXT,
                value REAL
            )
        """)

        cursor.execute("DELETE FROM data_structure")
        cursor.execute("DELETE FROM sensor_data")

        for f in self.fields:
            if f["transfer"]:
                cursor.execute("""
                    INSERT INTO data_structure VALUES (?, ?, ?, ?, ?, ?)
                """, (f['code'], f['order'], f['name'], f['type'], f['precision'], 1))

        for r in self.data_records:
            cursor.execute("""
                INSERT INTO sensor_data (sensor_id, location, zone, timestamp, value)
                VALUES (?, ?, ?, ?, ?)
            """, (r.sensor_id, r.location, r.zone, r.timestamp.strftime("%Y-%m-%d %H:%M"), r.value))

        conn.commit()
        conn.close()
        print(f"[Источник]: База данных создана и заполнена: {self.db_name}")

class ServerProgram:
    """Получает данные из БД, обрабатывает их и передает в Excel"""

    def __init__(self, db_name="system_data.db"):
        self.db_name = db_name
        self.processed_results = {}

    def load_and_process(self, target_date_str):
        if not os.path.exists(self.db_name):
            print("[Сервер]: Ошибка - файл .db не найден")
            return

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        query = """
            SELECT zone, AVG(value)
            FROM sensor_data
            WHERE timestamp LIKE ?
            GROUP BY zone
        """
        cursor.execute(query, (target_date_str + "%",))
        rows = cursor.fetchall()

        self.processed_results = {row[0]: row[1] for row in rows}
        conn.close()
        print(f"[Сервер]: Данные из БД загружены и обработаны для {target_date_str}")

    def transfer_to_visualizer(self):
        if not self.processed_results:
            print("[Сервер]: Нет данных для визуализации")
            return

        try:
            excel = win32com.client.Dispatch("Excel.Application")
            excel.Visible = False

            wb = excel.Workbooks.Add()
            ws = wb.Worksheets(1)
            ws.Name = "Отчет из БД"

            ws.Cells(1, 1).Value = "Номер зоны"
            ws.Cells(1, 2).Value = "Средняя температура (БД)"

            row = 2
            for zone, avg in self.processed_results.items():
                ws.Cells(row, 1).Value = f"Зона {zone}"
                ws.Cells(row, 2).Value = avg
                row += 1

            last_row = row - 1
            data_range = ws.Range(ws.Cells(1, 1), ws.Cells(last_row, 2))

            chart_obj = ws.Shapes.AddChart2(201, 4).Chart
            chart_obj.SetSourceData(Source=data_range)
            chart_obj.ChartTitle.Text = "Температура пара (Источник: SQLite)"

            excel.Visible = True
            print("[Сервер]: Результаты из БД переданы в Excel")

        except Exception as e:
            print(f"[Сервер]: Ошибка OLE: {e}")


if __name__ == "__main__":
    db_file = "system_data.db"

    source = SourceProgram(db_file)
    source.define_field(101, 1, "ID датчика", FieldType.NUMBER, 0, True)
    source.define_field(102, 2, "Зона", FieldType.NUMBER, 0, True)
    source.define_field(103, 3, "Температура", FieldType.NUMBER, 2, True)

    source.add_record(1, "Сектор А", 1, "2023-10-27 10:00", 250.5)
    source.add_record(2, "Сектор А", 1, "2023-10-27 10:30", 255.0)
    source.add_record(3, "Сектор Б", 2, "2023-10-27 10:00", 280.2)
    source.add_record(4, "Сектор Б", 2, "2023-10-27 11:00", 275.8)
    source.add_record(5, "Сектор В", 3, "2023-10-27 10:15", 240.0)

    source.export_to_db()

    server = ServerProgram(db_file)
    server.load_and_process("2023-10-27")

    server.transfer_to_visualizer()
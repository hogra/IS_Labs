import json
from datetime import datetime
from data_models import SensorData


class SourceProgram:

    def __init__(self):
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
        """Заполнение структуры значениями в таблице"""
        dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M")
        record = SensorData(sensor_id, location, zone, dt, value)
        self.data_records.append(record)

    def export_to_file(self, filename):
        self.fields.sort(key=lambda x: x["order"])

        export_package = {
            "structure": self.fields,
            "data": [
                {
                    "id": r.sensor_id,
                    "loc": r.location,
                    "zone": r.zone,
                    "time": r.timestamp.strftime("%Y-%m-%d %H:%M"),
                    "val": r.value
                } for r in self.data_records
            ]
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_package, f, ensure_ascii=False, indent=4)
        print(f"[Источник]: Структура и данные выгружены в {filename}")
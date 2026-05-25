from datetime import datetime

class FieldType:
    STRING = "строка"
    DATE = "дата"
    NUMBER = "число"

class SensorData:
    # для хранения записи о показании датчика
    def __init__(self, sensor_id, location, zone, timestamp, value):
        self.sensor_id = sensor_id
        self.location = location
        self.zone = zone
        self.timestamp = timestamp
        self.value = value
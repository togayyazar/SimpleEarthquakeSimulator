import json

from event.disaster import Earthquake
from model.city.city import City


class EventGeneratorConfiguration:
    pass


class EarthquakeGeneratorConfiguration(EventGeneratorConfiguration):
    def __init__(self, events=None, periodic=False, city=None):
        self.events = events
        self.periodic = periodic
        self.city = city

    @classmethod
    def load_from_file(cls, file_path: str):
        with open(file_path) as f:
            config_j = json.load(f)

        return cls(config_j["events"], config_j["periodic"], config_j["city"])

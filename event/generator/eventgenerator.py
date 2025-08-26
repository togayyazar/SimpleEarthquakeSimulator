from configparser import ConfigParser
from typing import List

import simpy

from effect.effect import Effect, EarthquakeEffect
from model.city.city import City
from event.disaster import Disaster, Earthquake
from model.city.citygenerator import CityGenerator
from model.city.configuration import CityGeneratorConfig
from . import Generator
from .configuration import EarthquakeGeneratorConfiguration


class EventGenerator(metaclass=Generator):
    def __init__(self, city: City):
        self.city = city

    def generate(self, *args, **kwargs) -> Disaster:
        pass


class EarthquakeGenerator(EventGenerator):

    def __init__(self, city: City, periodic: bool, events: List[Earthquake],
                 queue: simpy.Store = None, env: simpy.Environment = None):
        super().__init__(city)
        self.env = env
        self.earthquakes = events
        self.periodic = periodic
        self.next_queue = queue
        self.effect_logic = EarthquakeEffect(env, self.city)

    def generate(self, *args, **kwargs) -> Earthquake:
        self.earthquakes = sorted(self.earthquakes, key=lambda x: x.time)
        prev_time = 0
        for eq in self.earthquakes:
            delta = eq.time - prev_time
            yield self.env.timeout(delta)
            print(f"An earthquake occurred at {self.env.now} [{eq}]")
            self.effect_logic.affect_prob(eq)
            prev_time = eq.time
            print("-----------City Status------------")
            for structure in self.city.structures:
                print(f"Damage Level -> {structure.effect} | {structure}")

    #           self.next_queue.put(eq)

    @classmethod
    def from_config_file(cls, file_path: str):
        config = EarthquakeGeneratorConfiguration.load_from_file(file_path)

        if not isinstance(config.city, str):
            city_config = CityGeneratorConfig(config.city["name"], config.city["grid"],
                                              config.city["structures"], config.city['ground_mechanics_kernel'])
            city = CityGenerator(city_config).generate()
        else:
            city = None

        earthquakes = sorted([Earthquake.from_dict(e) for e in config.events], key=lambda x: x.time)
        periodic = config.periodic
        return cls(city, periodic, earthquakes)

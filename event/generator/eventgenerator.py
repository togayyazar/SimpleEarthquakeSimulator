from typing import List
import simpy
import random
from effect.effect import Effect, EarthquakeEffect
from emergency.emergency import Emergency
from model.city.city import City
from event.disaster import Disaster, Earthquake
from model.structure import DamageLevel
from . import Generator
from .configuration import EarthquakeGeneratorConfiguration


class EventGenerator(metaclass=Generator):
    def __init__(self, env: simpy.Environment = None, city: City = None, output_queue: simpy.Store = None):
        self.city = city
        self.output_queue = output_queue
        self.env = env
        self.history = []

    def generate(self, *args, **kwargs) -> Disaster:
        pass

    @classmethod
    def from_config_file(cls, file_path: str):
        pass


class EarthquakeGenerator(EventGenerator):

    def __init__(self, periodic: bool = None, events: List[Earthquake] = None, city: City = None,
                 env: simpy.Environment = None, output_queue: simpy.Store = None, arrival_rate: float = None):
        super().__init__(city, output_queue)
        self.env = env
        self.earthquakes = events
        self.periodic = periodic
        self.arrival_rate = arrival_rate
        self.effect_logic = EarthquakeEffect(self.city)

    def set_city(self, city: City):
        self.city = city
        self.effect_logic.city = city

    def generate(self, *args, **kwargs) -> Earthquake:
        self.earthquakes = sorted(self.earthquakes, key=lambda x: x.time)
        prev_time = 0

        for eq in self.earthquakes:
            delta = eq.time - prev_time
            yield self.env.timeout(delta)
            print(f"An earthquake occurred at {self.env.now} [{eq}]")
            self.effect_logic.affect_prob(eq)
            prev_time = eq.time

            for structure in self.city.structures:
                if structure.effect != DamageLevel.NONE:
                    emergency = Emergency(structure.location, structure.effect, structure.number_of_people)
                    #if structure.effect == DamageLevel.COMPLETE and structure.resilience_factor <= 0.4:
                    #    continue

                    self.history.append(emergency)
                    if self.output_queue:
                        interval = random.expovariate(self.arrival_rate(self.env.now))
                        yield self.env.timeout(interval)
                        emergency.data['reg_process_queue_entrance'] = self.env.now
                        yield self.output_queue.put(emergency)

    @classmethod
    def from_config_file(cls, file_path: str):
        config = EarthquakeGeneratorConfiguration.load_from_file(file_path)
        earthquakes = sorted([Earthquake.from_dict(e) for e in config.events], key=lambda x: x.time)
        periodic = config.periodic
        arrival_rate = config.arrival_rate
        return cls(periodic, earthquakes, arrival_rate=arrival_rate)

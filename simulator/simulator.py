from typing import List, Union, Callable

import simpy
from event.generator.eventgenerator import EventGenerator, EarthquakeGenerator
from model.city.citygenerator import CityGenerator
from process.process import Process
import abc

from resources.resource import Resource


class Simulator:
    def __init__(self, city_generator: Union[CityGenerator, str] = None,
                 event_generator: Union[EventGenerator, str] = None,
                 processes: List[Process] = None,
                 ):
        self.environment = simpy.Environment()
        self.city_generator = city_generator
        self.event_generator = event_generator
        self.processes = processes
        self.city = None

    def build(self):
        if isinstance(self.city_generator, str):
            city_generator = CityGenerator.from_config_file(self.city_generator)
        else:
            city_generator = self.city_generator

        city = city_generator.generate()

        self.city = city

        if isinstance(self.event_generator, str):
            event_generator = EarthquakeGenerator.from_config_file(self.event_generator)
        else:
            event_generator = self.event_generator

        self.event_generator = event_generator

        event_generator.set_city(city)
        event_generator.env = self.environment
        self.event_generator.city = city

        self.processes[0].env = self.environment
        self.processes[0].input_queue = simpy.Store(self.environment)
        event_generator.output_queue = self.processes[0].input_queue

        i = 1
        while i < len(self.processes):
            process = self.processes[i]
            process.input_queue = simpy.Store(self.environment)
            self.processes[i].env = self.environment
            self.processes[i - 1].output_queue = process.input_queue
            i += 1


    def run(self,until=None):
        self.environment.process(self.event_generator.generate())
        for process in self.processes:
            process._process()
        self.environment.run(until=until)

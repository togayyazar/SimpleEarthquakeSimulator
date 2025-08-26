import simpy

from eventgenerator.eventgenerator import EventGenerator


class Simulator:
    def __init__(self, env: simpy.Environment = None,
                 event_generator: EventGenerator = None
                 ):
        self.environment = env if env else simpy.Environment()


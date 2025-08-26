from coordinatesystem.location import Location2D
from . import Event


class Disaster(metaclass=Event):
    def __init__(self, time=None, source_location=None, description=None):
        self.time = time
        self.source_location = source_location
        self.description = description


class Earthquake(Disaster):
    def __init__(self, time=None, source_location=None, description=None, magnitude=None, depth=None):
        super().__init__(time, source_location, description)
        self.magnitude = magnitude
        self.depth = depth

    def __str__(self):
        return f"Earthquake(time={self.time}, source_location={self.source_location}, description={self.description}, magnitude={self.magnitude}, depth={self.depth})"

    def __repr__(self):
        return self.__str__()

    @classmethod
    def from_dict(cls, data):
        return cls(
            time=data.get('time'),
            source_location=Location2D(data.get('source_location')[0], data.get('source_location')[1]),
            description=data.get('description'),
            magnitude=data.get('magnitude'),
            depth=data.get('depth')
        )


class Flood(Disaster):
    def __init__(self, time=None, source_location=None, description=None, water_level=None, intensity=None):
        super().__init__(time, source_location, description)
        self.water_level = water_level
        self.intensity = intensity


class Fire(Disaster):
    def __init__(self, time=None, source_location=None, description=None, intensity=None):
        super().__init__(time, source_location, description)
        self.intensity = intensity

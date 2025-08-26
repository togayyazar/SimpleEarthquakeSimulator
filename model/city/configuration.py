import json


class CityGeneratorConfig:
    def __init__(self, name=None, grid=None, structures=None, ground_mechs=None):
        self.name = name
        self.grid = grid
        self.structures = structures
        self.ground_mechanics_kernel = ground_mechs

    @classmethod
    def load_from_file(cls, file_path: str):
        with open(file_path) as f:
            config_j = json.load(f)
        config = cls(config_j['name'], config_j['grid'], config_j['structures'], config_j['ground_mechanics_kernel'])
        return config

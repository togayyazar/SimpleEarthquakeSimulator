import json


class CityGeneratorConfigBase:
    @classmethod
    def load_from_file(cls, file_path: str):
        with open(file_path) as f:
            config_j = json.load(f)
        if config_j['type'].lower() == 'manual':
            config = CityGeneratorConfig.load_from_file(file_path)
        else:
            config = RandomCityGeneratorConfig.load_from_file(file_path)
        return config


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


class RandomCityGeneratorConfig:
    def __init__(self, name=None, grid=None,
                 structure_types=None,
                 ground_mechs=None,
                 number_of_people_structure=None,
                 structure_type_probabilities=None,
                 n_partitions=None,
                 resilience_factor_interval=None):
        self.name = name
        self.grid = grid
        self.structure_types = structure_types
        self.ground_mechanics_kernel = ground_mechs
        self.number_of_people_structure = number_of_people_structure
        self.structure_type_probabilities = structure_type_probabilities
        self.n_partitions = n_partitions
        self.resilience_factor_interval = resilience_factor_interval

    @classmethod
    def load_from_file(cls, file_path: str):
        with open(file_path) as f:
            config_j = json.load(f)
        config = cls(config_j['name'],
                     config_j['grid'],
                     config_j['structure_types'],
                     config_j['ground_mechanics_kernel'],
                     config_j['number_of_people_structure'],
                     config_j['structure_type_probabilities'],
                     config_j['n_partitions'],
                     config_j['resilience_factor_interval'])

        return config

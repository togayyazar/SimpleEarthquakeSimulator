from typing import List
from enum import Enum
from coordinatesystem.location import Location2D
from . import Data


class StructureBuilder:
    @staticmethod
    def from_dict(conf):
        structure_type = conf.get("type").lower()
        if structure_type == "infrastructure":
            return Infrastructure.from_dict(conf)
        elif structure_type == "public_service":
            return PublicService.from_dict(conf)
        elif structure_type == "residence":
            return Residence.from_dict(conf)
        else:
            raise ValueError(f"Unknown structure type: {structure_type}")


class StructureType(Enum):
    RESIDENCE = "RESIDENCE"
    MUSEUM = "MUSEUM"
    HISTORICAL_BUILDING = "HISTORICAL_BUILDING"
    BRIDGE = "BRIDGE"
    RELIGIOUS_BUILDING = "RELIGIOUS_BUILDING"
    SPORTS_CENTER = "SPORTS_CENTER"
    FINANCE_CENTER = "FINANCE_CENTER"
    FIREFIGHTERS_AND_SECURITY_FORCES_FACILITY = "FIREFIGHTERS_AND_SECURITY_FORCES_FACILITY"
    ELECTRICITY_GAS_WATER_NETWORK = "ELECTRICITY_GAS_WATER_NETWORK"
    OFFICE_BUILDING_AND_COMMUNICATION = "OFFICE_BUILDING_AND_COMMUNICATION"
    SHOP = "SHOP"
    SHOPPING_CENTER = "SHOPPING_CENTER"
    GOVERNMENT_BUILDING = "GOVERNMENT_BUILDING"
    HOSPITAL = "HOSPITAL"
    SCHOOL = "SCHOOL"


class Status(Enum):
    OPERATIONAL = "OPERATIONAL"
    DAMAGED = "DAMAGED"
    DESTROYED = "DESTROYED"


class DamageLevel(Enum):
    NONE = "NONE"
    MINOR = "MINOR"
    MODERATE = "MODERATE"
    SEVERE = "SEVERE"
    COMPLETE = "COMPLETE"





class Structure(metaclass=Data):
    def __init__(self, name=None, location: Location2D = None, structure_id=None, category: StructureType = None,
                 status: Status = None
                 ):
        self.category = category
        self.name = name
        self.location = location
        self.structure_id = structure_id
        self.status = status


class Complex(Structure):
    def __init__(self, name, structures: List[Structure] = None):
        self.name = name
        self.structures = structures if structures is not None else []


class SingleBuilding(Structure):
    def __init__(self, name=None, location: Location2D = None, category: StructureType = None, structure_id=None,
                 status=None, number_of_people=0):
        super().__init__(name, location, structure_id=structure_id, status=status)
        self.category = category
        self.number_of_people = number_of_people


class Infrastructure(SingleBuilding):
    def __init__(self, name=None, location: Location2D = None, category: StructureType = None, structure_id=None,
                 status=None, number_of_people=0):
        super().__init__(name, location, category, structure_id, status=status, number_of_people=number_of_people)

    @classmethod
    def from_dict(cls, conf):
        return cls(
            name=conf.get("name"),
            location=Location2D(conf["location"][0], conf["location"][1]),
            category=StructureType[conf["category"].upper()],
            structure_id=conf.get("structure_id"),
            status=Status[conf.get("status", "OPERATIONAL").upper()]
        )


class PublicService(SingleBuilding):
    def __init__(self, name=None, location: Location2D = None, category: StructureType = None, structure_id=None,
                 status=None,
                 number_of_people=0):
        super().__init__(name, location, category, structure_id, status=status, number_of_people=number_of_people)

    @classmethod
    def from_dict(cls, conf):
        return cls(
            name=conf.get("name"),
            location=Location2D(conf["location"][0], conf["location"][1]),
            category=StructureType[conf["category"].upper()],
            structure_id=conf.get("structure_id"),
            number_of_people=conf.get("n_people", 0),
            status=Status[conf.get("status", "OPERATIONAL").upper()]
        )


class Residence(SingleBuilding):
    def __init__(self, name=None, location: Location2D = None, category: StructureType = None, structure_id=None,
                 status=None,
                 number_of_people=0):
        super().__init__(name, location, category, structure_id, status=status, number_of_people=number_of_people)

    def __str__(self):
        return f"Residence(name={self.name}, location={self.location}, category={self.category}, structure_id={self.structure_id}, number_of_people={self.number_of_people})"

    def __repr__(self):
        return f"Residence(name={self.name}, location={self.location}, category={self.category}, structure_id={self.structure_id}, number_of_people={self.number_of_people})"

    @classmethod
    def from_dict(cls, conf):
        return cls(
            name=conf.get("name"),
            location=Location2D(conf["location"][0], conf["location"][1]),
            category=StructureType[conf["category"].upper()],
            structure_id=conf.get("structure_id"),
            number_of_people=conf.get("n_people", 0),
            status=Status[conf.get("status", "OPERATIONAL").upper()]
        )

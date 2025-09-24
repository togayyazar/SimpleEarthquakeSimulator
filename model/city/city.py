from typing import List

import numpy as np

from coordinatesystem.grid import Grid2D
from coordinatesystem.location import Location2D
from model.structure import Structure


class City:
    def __init__(self, name: str, coordinate_system: Grid2D, structures: List[Structure] = None):
        self.name = name
        self.grid = coordinate_system
        self.structures = structures if structures is not None else []

    def add_structure(self, structure: Structure, location: Location2D):
        self.structures.append(structure)
        self.grid.add(structure, location)

    def empty_location(self, location: Location2D):
        return self.grid.remove(location)

    def remove_structure(self, structure: Structure):
        if structure in self.structures:
            self.structures.remove(structure)
            self.empty_location(structure.location)
        else:
            raise ValueError(f"Structure {structure} not found in city {self.name}")

    def get_resilience_factor_array(self):
        res_fact = []
        for i in range(self.grid.rows):
            row = []
            for j in range(self.grid.cols):
                cell = self.grid.grid[i][j]
                row.append(cell.resilience_factor)
            res_fact.append(row)
        return np.array(res_fact)

    def get_partition_array(self):
        partitions = []
        for i in range(self.grid.rows):
            row = []
            for j in range(self.grid.cols):
                cell = self.grid.grid[i][j]
                row.append(cell.partition)
            partitions.append(row)
        return np.array(partitions)

    def get_filled_locations_mask(self):
        mask = []
        for i in range(self.grid.rows):
            row = []
            for j in range(self.grid.cols):
                cell = self.grid.grid[i][j]
                if cell.is_empty():
                    row.append(False)
                else:
                    row.append(True)
            mask.append(row)
        return np.array(mask)

    def __getitem__(self, item: Location2D):
        return self.grid[item].obj

from typing import Tuple, List

import numpy as np

from coordinatesystem.grid import Grid2D
from coordinatesystem.location import Location2D
from model.city.city import City
from model.city.configuration import CityGeneratorConfig
import json

from model.structure import StructureBuilder


class CityGenerator:
    def __init__(self, config: CityGeneratorConfig):
        self.config = config

    def generate(self) -> City:
        name = self.config.name
        grid: Grid2D = Grid2D.from_dict(self.config.grid)
        kernel = MechanicsKernel(center_xy=self.config.ground_mechanics_kernel["center"],
                                 L_major=self.config.ground_mechanics_kernel["L_major"],
                                 L_minor=self.config.ground_mechanics_kernel["L_minor"],
                                 angle_deg=self.config.ground_mechanics_kernel["angle_deg"],
                                 profile=self.config.ground_mechanics_kernel["profile"],
                                 lam=self.config.ground_mechanics_kernel["lam"],
                                 p=self.config.ground_mechanics_kernel["p"],
                                 orientation=self.config.ground_mechanics_kernel["orientation"])
        city = City(name=name, coordinate_system=grid)
        for cell in city.grid.iter_cells():
            cell.res_factor = kernel.at(cell.location.x, cell.location.y)

        for structure in self.config.structures:
            structure = StructureBuilder.from_dict(structure)
            city.add_structure(structure, structure.location)
        return city

    @classmethod
    def from_config_file(cls, config_file: str):
        config = CityGeneratorConfig.load_from_file(config_file)
        return cls(config)


def _cov_from_lengths(L_major, L_minor, angle_deg=0.0):
    th = np.deg2rad(angle_deg)
    c, s = np.cos(th), np.sin(th)
    R = np.array([[c, -s], [s, c]])
    D = np.diag([L_major ** 2, L_minor ** 2])
    return R @ D @ R.T


class MechanicsKernel:

    def __init__(self, center_xy, *, L_major, L_minor, angle_deg=0.0,
                 profile="gauss", lam=None, p=2.0, orientation="center_strong"):
        self.cx, self.cy = map(float, center_xy)
        Sigma = _cov_from_lengths(L_major, L_minor, angle_deg)
        invS = np.linalg.inv(Sigma)
        self.ax = invS[0, 0]
        self.b = 0.5 * (invS[0, 1] + invS[1, 0])
        self.cycoef = invS[1, 1]
        self.profile = profile
        self.p = p
        self.lam = float(L_major if lam is None else lam)
        self.sign = +1.0 if orientation == "center_strong" else -1.0

    def _dist(self, x, y):
        dx = x - self.cx
        dy = y - self.cy
        d2 = self.ax * dx * dx + 2 * self.b * dx * dy + self.cycoef * dy * dy
        return float(np.sqrt(d2)) if d2 > 0 else 0.0

    def at(self, x, y):
        d = self._dist(x, y)
        if self.profile == "gauss":
            w = np.exp(- (d / self.lam) ** self.p)  # in [0,1]
        elif self.profile == "sigmoid":
            k = self.lam / 4.0
            w = 1.0 / (1.0 + np.exp((d - self.lam) / k))  # in [0,1]
        else:
            raise ValueError("profile must be 'gauss' or 'sigmoid'")
        u = 2.0 * w - 1.0  # map to [-1,1]
        return float(np.clip(self.sign * u, -1.0, 1.0))


class AreaResFactor:
    @staticmethod
    def assign_res(city: City, x_0: Location2D, x_1: Location2D, y_0: Location2D, y_1: Location2D, res_factor: float):
        r_0 = city.grid.index_of(x_0)
        r_1 = city.grid.index_of(x_1)
        c_0 = city.grid.index_of(y_0)
        c_1 = city.grid.index_of(y_1)


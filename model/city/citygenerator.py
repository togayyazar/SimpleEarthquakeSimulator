import json
import random

import numpy
import numpy as np
from numpy.random import sample

from coordinatesystem.grid import Grid2D
from model.city.city import City
from model.city.configuration import CityGeneratorConfig, CityGeneratorConfigBase, RandomCityGeneratorConfig
import itertools
from model.structure import StructureBuilder, SingleBuilding, StructureType, Status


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
            cell.resilience_factor = kernel.at(cell.location.x, cell.location.y)

        for structure in self.config.structures:
            structure = StructureBuilder.from_dict(structure)
            city.add_structure(structure, structure.location)
        return city

    @classmethod
    def from_config_file(cls, config_file: str):
        with open(config_file) as f:
            config_j = json.load(f)
        if config_j['type'].lower() == 'manual':
            config = CityGeneratorConfigBase.load_from_file(config_file)
            return cls(config)
        else:
            return RandomCityGenerator.from_config_file(config_file)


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
        return float(np.clip(self.sign * u, 0, 1.0))


class RandomCityGenerator:
    def __init__(self, config: RandomCityGeneratorConfig):
        self.config = config

    def generate(self) -> City:
        name = self.config.name
        grid: Grid2D = Grid2D.from_dict(self.config.grid)

        city = City(name=name, coordinate_system=grid)
        m = grid.rows
        n = grid.cols

        centers = random.sample(list(itertools.product(range(m), range(n))), self.config.n_partitions)
        partitions = {c: i for i, c in enumerate(centers)}
        partitions_reverse = {i: c for i, c in enumerate(centers)}

        for i in range(m):
            for j in range(n):
                vec_i_j = np.array([i, j])
                min_index = -1
                min_dist = np.finfo(np.float64).max
                for loc, p in partitions.items():
                    vec_p = np.array(loc)
                    dist = numpy.linalg.norm(vec_i_j - vec_p)
                    if dist < min_dist:
                        min_dist = dist
                        min_index = p
                city.grid.grid[i][j].partition = min_index

        st_id = 1

        res_factor_interval = self.config.resilience_factor_interval
        res_factors = {}

        for p_index, center in partitions_reverse.items():
            res_factor = random.uniform(res_factor_interval[0], res_factor_interval[1])
            res_factors[p_index] = res_factor

        for cell in city.grid.iter_cells():
            structure_type = self.sample_from_dict(self.config.structure_type_probabilities, 1)
            if structure_type == "NONE":
                cell.resilience_factor = res_factors[cell.partition]
                continue
            num_people_range = self.config.number_of_people_structure[structure_type]
            number_of_people = random.randint(num_people_range[0], num_people_range[1] + 1)
            structure = SingleBuilding(location=cell.location,
                                       category=StructureType[structure_type],
                                       structure_id=st_id,
                                       status=Status.OPERATIONAL,
                                       number_of_people=number_of_people)
            structure.partition = cell.partition
            structure.resilience_factor = res_factors[structure.partition]
            cell.resilience_factor = structure.resilience_factor
            city.add_structure(structure, structure.location)
            st_id += 1

        city.res_factors = res_factors

        '''
        kernel = MechanicsKernel(center_xy=self.config.ground_mechanics_kernel["center"],
                                 L_major=self.config.ground_mechanics_kernel["L_major"],
                                 L_minor=self.config.ground_mechanics_kernel["L_minor"],
                                 angle_deg=self.config.ground_mechanics_kernel["angle_deg"],
                                 profile=self.config.ground_mechanics_kernel["profile"],
                                 lam=self.config.ground_mechanics_kernel["lam"],
                                 p=self.config.ground_mechanics_kernel["p"],
                                 orientation=self.config.ground_mechanics_kernel["orientation"])
        '''
        return city

    @classmethod
    def from_config_file(cls, config_file: str):
        config = CityGeneratorConfigBase.load_from_file(config_file)
        return cls(config)

    @classmethod
    def sample_from_dict(cls, d, k=1, replace=True, rng=None, tol=1e-12, strict=False):
        if not d:
            raise ValueError("Empty distribution.")

        labels = np.array(list(d.keys()), dtype=object)
        p = np.array(list(d.values()), dtype=float)

        if (p < 0).any() or not np.isfinite(p).all():
            raise ValueError("Probabilities must be non-negative, finite numbers.")

        s = p.sum()
        if not np.isclose(s, 1.0, rtol=0.0, atol=tol):
            if strict:
                raise ValueError(f"Probabilities must sum to 1 (got {s}).")
            p = p / s

        if rng is None:
            rng = np.random.default_rng()

        if k == 1:
            return rng.choice(labels, p=p)

        if not replace and k > (p > 0).sum():
            raise ValueError("k exceeds number of nonzero-probability labels when sampling without replacement.")

        return rng.choice(labels, size=k, replace=replace, p=p).tolist()

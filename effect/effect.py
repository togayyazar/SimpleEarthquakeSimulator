import abc
import numpy as np
from scipy.stats import norm

from coordinatesystem.location import Location2D
from event.disaster import Earthquake
from model.city.city import City
from model.structure import DamageLevel
import simpy


class Effect(abc.ABC):
    def __init__(self, env: simpy.Environment, city: City):
        self.city = city
        self.effect_queue = simpy.Store(env)

    @abc.abstractmethod
    def affect_prob(self, earthquake: Earthquake):
        pass


class EarthquakeEffect(Effect):

    def __init__(self, env: simpy.Environment, city: City):
        super().__init__(env, city)

    def affect_prob(self, earthquake: Earthquake):
        for structure in self.city.structures:
            distance = self._euclidean(earthquake.source_location, structure.location, earthquake.depth)
            params = {"a0": -3.5, "a1": 1.0, "a2": 0, "a3": 0.35, "sigma_lnIM": 0.6, "theta0": 0.8,
                      "beta_c": 0.5, "return_array": True}

            structure_location = structure.location
            gm = self.city.grid[structure_location].res_factor
            measure_of_effect = self.collapse_prob(earthquake.magnitude, distance, gm, 0, params)
            damage_level = self.sample_categorical(measure_of_effect["array"], n_sims=1)

            structure.effect = damage_level

    @classmethod
    def sample_categorical(cls, prob_stack, n_sims=1, rng=None, return_labels=True):
        LABELS = np.array(
            [DamageLevel.NONE, DamageLevel.MINOR, DamageLevel.MODERATE, DamageLevel.SEVERE, DamageLevel.COMPLETE])
        prob_stack = np.asarray(prob_stack)
        if rng is None:
            rng = np.random.default_rng()

        cdf = np.cumsum(prob_stack, axis=-1)
        cdf[..., -1] = 1.0

        u = rng.random(prob_stack.shape[:-1] + (n_sims,))  # (..., n_sims)

        idx = np.sum(u[..., None] > cdf[..., None, :], axis=-1)  # (..., n_sims)

        if n_sims == 1:
            idx = np.squeeze(idx, axis=-1)

        if return_labels:
            return LABELS[idx]
        return idx

    @classmethod
    def _euclidean(cls, source_location: Location2D, structure_location: Location2D, depth: float,
                   cell_size=1) -> float:
        dx = (structure_location.x - source_location.x) * cell_size
        dy = (structure_location.y - source_location.y) * cell_size
        return np.sqrt(dx * dx + dy * dy + depth ** 2)

    @classmethod
    def mu_lnIM(cls, M, R, S, a0=-1.0, a1=1.0, a2=1.0, a3=-1.0):
        return a0 + a1 * M + a2 * np.log(R) + a3 * S

    @classmethod
    def collapse_prob(cls, M, R_km, S, rho, params):
        mu = cls.mu_lnIM(
            M, R_km, S,
            a0=params.get("a0", -1.5),
            a1=params.get("a1", 1.0),
            a2=params.get("a2", -1.3),
            a3=params.get("a3", -0.35),
        )

        sigma_lnIM = params.get("sigma_lnIM", 0.6)

        thetas = np.asarray(params.get("thetas", [0.20, 0.35, 0.60, 0.90]), dtype=float)  # (Minor..Complete)
        betas = np.asarray(params.get("betas", [0.55, 0.55, 0.60, 0.65]), dtype=float)
        gamma = params.get("gamma", 0.7)
        enforce = params.get("enforce_monotonic", True)

        denom = np.sqrt(sigma_lnIM ** 2 + betas ** 2)  # shape (4,)
        mu_expanded = np.asarray(mu)[..., None]  # (...,1)
        rho_expanded = np.asarray(rho)[..., None]  # (...,1)

        z = (mu_expanded - np.log(thetas) - gamma * rho_expanded) / denom
        p_ge = norm.cdf(z)

        if enforce:
            p_ge[..., 1] = np.minimum(p_ge[..., 1], p_ge[..., 0])
            p_ge[..., 2] = np.minimum(p_ge[..., 2], p_ge[..., 1])
            p_ge[..., 3] = np.minimum(p_ge[..., 3], p_ge[..., 2])

        p_none = 1.0 - p_ge[..., 0]
        p_minor = p_ge[..., 0] - p_ge[..., 1]
        p_moderate = p_ge[..., 1] - p_ge[..., 2]
        p_severe = p_ge[..., 2] - p_ge[..., 3]
        p_complete = p_ge[..., 3]

        clip = lambda x: np.clip(x, 0.0, 1.0)
        p_none, p_minor, p_moderate, p_severe, p_complete = map(
            clip, (p_none, p_minor, p_moderate, p_severe, p_complete)
        )

        result = {
            DamageLevel.NONE: p_none,
            DamageLevel.MINOR: p_minor,
            DamageLevel.MODERATE: p_moderate,
            DamageLevel.SEVERE: p_severe,
            DamageLevel.COMPLETE: p_complete,
        }

        if params.get("return_array", False):
            result["array"] = np.stack(
                [p_none, p_minor, p_moderate, p_severe, p_complete], axis=-1
            )  # last axis = categories in this order

        return result

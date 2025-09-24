import math
from numbers import Number
from typing import Tuple, List, Dict, Iterator
import numpy as np
from .location import Location2D
from enum import Enum


class Origin(Enum):
    CENTER = "center"
    TOP_LEFT = "top_left"
    TOP_RIGHT = "top_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_RIGHT = "bottom_right"


class Grid2D:
    class Cell:
        def __init__(self, location: Location2D, obj: object = None):
            self.location = location
            self.obj = obj
            self.partition = None

        def __repr__(self):
            return f"Cell(location={self.location}, object={self.obj})"

        def __str__(self):
            return f"Cell at {self.location} with object {self.obj if self.obj else 'None'}"

        def is_empty(self):
            return self.obj is None

    def __init__(self, m: int, n: int, origin_location: Origin = Origin.TOP_LEFT):
        self.rows = m
        self.cols = n
        self.origin_location = origin_location
        self.grid = [[Grid2D.Cell(Location2D(*self._xy(r, c))) for c in range(self.cols)] for r in range(self.rows)]

    def add(self, obj: object, location: Location2D):
        obj.location = location
        r, c = self.index_of(obj.location, mode="exact")
        self.grid[r][c].location = obj.location
        self.grid[r][c].obj = obj

    def remove(self, location: Location2D):
        r, c = self.index_of(location, mode="exact")
        cell = self.grid[r][c]
        if cell.obj is None:
            raise ValueError(f"No object found at location {location}")
        obj = cell.obj
        cell.obj = None
        return obj

    @staticmethod
    def _require_int(v: float, tol: float = 1e-9) -> int:
        iv = int(round(v))
        if abs(v - iv) > tol:
            raise ValueError(f"value {v} is not at a cell center (got {v})")
        return iv

    def index_of(self, location: Location2D,
                 mode: str = "nearest",
                 clamp: bool = False
                 ) -> Tuple[int, int]:
        x0, y0 = self._origin_offsets()
        col_f = location.x + x0
        row_f = location.y + y0

        if mode == "nearest":
            c = int(round(col_f))
            r = int(round(row_f))
        elif mode == "floor":
            c = math.floor(col_f + 1e-12)
            r = math.floor(row_f + 1e-12)
        elif mode == "exact":
            c = self._require_int(col_f)
            r = self._require_int(row_f)
        else:
            raise ValueError("mode must be 'nearest', 'floor', or 'exact'")

        if clamp:
            c = max(0, min(self.cols - 1, c))
            r = max(0, min(self.rows - 1, r))
        else:
            if not (0 <= r < self.rows and 0 <= c < self.cols):
                raise IndexError(f"location {(location.x, location.y)} maps to {(r, c)} which is outside the grid")

        return r, c

    def _origin_offsets(self) -> Tuple[float, float]:
        if self.origin_location is Origin.TOP_LEFT:
            return 0.0, 0.0
        if self.origin_location is Origin.TOP_RIGHT:
            return self.cols - 1, 0.0
        if self.origin_location is Origin.BOTTOM_LEFT:
            return 0.0, self.rows - 1
        if self.origin_location is Origin.BOTTOM_RIGHT:
            return self.cols - 1, self.rows - 1
        if self.origin_location is Origin.CENTER:
            return (self.cols - 1) / 2.0, (self.rows - 1) / 2.0
        else:
            raise ValueError(f"Unsupported origin: {self.origin_location}")

    @staticmethod
    def _maybe_int(v: float) -> Number:
        r = round(v)
        return int(r) if abs(v - r) < 1e-12 else v

    def _xy(self, row: int, col: int) -> Tuple[Number, Number]:
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            raise IndexError("row/col out of bounds")
        x0, y0 = self._origin_offsets()
        x = self._maybe_int(col - x0)
        y = self._maybe_int(row - y0)
        return x, y

    def iter_cells(self) -> Iterator[Cell]:
        for r in range(self.rows):
            for c in range(self.cols):
                yield self.grid[r][c]

    def __iter__(self) -> Iterator[Cell]:
        return (cell for row in self.grid for cell in row)

    def __getitem__(self, item: Location2D):
        r, c = self.index_of(item, mode="exact")
        return self.grid[r][c]

    def __setitem__(self, key: Location2D, value: object):
        self.add(value, key)

    @classmethod
    def from_dict(cls, conf) -> 'Grid2D':
        m = conf['grid_size'][0]
        n = conf['grid_size'][1]
        origin = Origin[conf['origin'].upper()]
        return cls(m, n, origin_location=origin)

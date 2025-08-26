import numpy as np


class Location2D:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"Location2D(x={self.x}, y={self.y})"

    def __repr__(self):
        return f"Location2D(x={self.x}, y={self.y})"

    def __eq__(self, other):
        if not isinstance(other, Location2D):
            return False
        return self.x == other.x and self.y == other.y

    def __sub__(self, other):
        if not isinstance(other, Location2D):
            raise TypeError("Subtraction can only be performed between two Location2D instances.")
        return self.vector() - other.vector()

    def __add__(self, other):
        if not isinstance(other, Location2D):
            raise TypeError("Addition can only be performed between two Location2D instances.")
        return self.vector() + other.vector()

    def vector(self):
        return np.array([self.x, self.y])

    def distance(self, other):
        if not isinstance(other, Location2D):
            raise TypeError("Distance can only be calculated between two Location2D instances.")
        return np.linalg.norm(self.vector() - other.vector())

    def to_tuple(self):
        return self.x, self.y

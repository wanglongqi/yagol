import numpy as np
from game.rules import Rules

class Grid:
    def __init__(self, width, height, rules=None, algorithm=None):
        self.width = width
        self.height = height
        self.cells = np.zeros((height, width), dtype=np.int8)
        self.rules = rules if rules else Rules()
        self.generation = 0
        from game.algorithms import LoopAlgorithm
        self.algorithm = algorithm if algorithm else LoopAlgorithm()

    def get_cell(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.cells[y, x]
        return 0

    def set_cell(self, x, y, value):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.cells[y, x] = value

    def toggle_cell(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.cells[y, x] = 1 - self.cells[y, x]

    def count_neighbors(self, x, y):
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = (x + dx) % self.width, (y + dy) % self.height
                count += self.cells[ny, nx]
        return count

    def step(self) -> None:
        self.algorithm.step(self)

    def step_timed(self) -> float:
        import time
        start = time.perf_counter()
        self.step()
        return (time.perf_counter() - start) * 1000  # ms

    def randomize(self, density=0.2):
        self.cells = (np.random.random((self.height, self.width)) < density).astype(np.int8)
        self.generation = 0

    def clear(self):
        self.cells = np.zeros((self.height, self.width), dtype=np.int8)
        self.generation = 0

    def to_dict(self) -> dict:
        return {
            "width": self.width,
            "height": self.height,
            "cells": self.cells.tolist(),
            "generation": self.generation,
            "rules": {
                "birth": list(sorted(int(b) for b in self.rules.birth)),
                "survival": list(sorted(int(s) for s in self.rules.survival))
            },
            "algorithm": self.algorithm.name
        }

    @classmethod
    def from_dict(cls, data: dict, algorithm=None):
        grid = cls(data["width"], data["height"], algorithm=algorithm)
        grid.cells = np.array(data["cells"], dtype=np.int8)
        grid.generation = data.get("generation", 0)
        return grid

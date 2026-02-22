import numpy as np
from game.epidemic.models import SEIRState
from typing import List, Tuple

class SocialDistancing:
    def __init__(self, max_neighbors: int = 8):
        self.max_neighbors = max_neighbors
    
    def apply(self, simulation):
        simulation.social_distance_neighbors = self.max_neighbors

class VaccinationStrategy:
    def __init__(self, coverage: float = 0.5):
        self.coverage = min(1.0, max(0.0, coverage))
    
    def apply(self, simulation):
        grid = simulation.grid
        susceptible: List[Tuple[int, int]] = []
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.cells[y, x] == SEIRState.SUSCEPTIBLE.value:
                    susceptible.append((x, y))
        
        if not susceptible:
            return
        
        n_vaccinate = int(len(susceptible) * self.coverage)
        if n_vaccinate == 0:
            return
        
        to_vaccinate = np.random.choice(len(susceptible), size=n_vaccinate, replace=False)
        for idx in to_vaccinate:
            x, y = susceptible[idx]
            grid.cells[y, x] = SEIRState.RECOVERED.value

class TestingStrategy:
    def __init__(self, detection_rate: float = 0.5):
        self.detection_rate = min(1.0, max(0.0, detection_rate))
    
    def apply(self, simulation):
        grid = simulation.grid
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.cells[y, x] == SEIRState.INFECTED.value:
                    if np.random.random() < self.detection_rate:
                        grid.cells[y, x] = SEIRState.RECOVERED.value

class LockdownZone:
    def __init__(self, x1: int, y1: int, x2: int, y2: int):
        self.x1, self.y1 = min(x1, x2), min(y1, y2)
        self.x2, self.y2 = max(x1, x2), max(y1, y2)
        self.active = True
    
    def is_in_zone(self, x: int, y: int) -> bool:
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2
    
    def apply(self, simulation):
        pass

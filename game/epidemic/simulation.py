import numpy as np
from game.epidemic.models import SEIRGrid, SEIRParams, SEIRState
from typing import List, Dict, Optional

class EpidemicSimulation:
    def __init__(self, width: int, height: int, params: Optional[SEIRParams] = None, initial_infected: int = 5):
        self.grid = SEIRGrid(width, height, params)
        self.initial_infected = initial_infected
        self.social_distance_neighbors = 8
        self.history: List[Dict[SEIRState, int]] = []
        self._init_infected()
    
    def _init_infected(self):
        total_cells = self.grid.width * self.grid.height
        n_infected = min(self.initial_infected, total_cells)
        if n_infected <= 0:
            return
        positions = np.random.choice(total_cells, size=n_infected, replace=False)
        for pos in positions:
            x = int(pos % self.grid.width)
            y = int(pos // self.grid.width)
            self.grid.infect(x, y)
    
    def step(self):
        new_cells = self.grid.cells.copy()
        h, w = self.grid.height, self.grid.width
        params = self.grid.params
        
        for y in range(h):
            for x in range(w):
                state = self.grid.cells[y, x]
                
                if state == SEIRState.SUSCEPTIBLE.value:
                    neighbors = self.grid.count_infected_neighbors(x, y)
                    effective_neighbors = min(neighbors, self.social_distance_neighbors)
                    if effective_neighbors > 0:
                        prob = 1 - (1 - params.infection_rate) ** effective_neighbors
                        if np.random.random() < prob:
                            new_cells[y, x] = SEIRState.EXPOSED.value
                            self.grid.days_exposed[y, x] = 0
                
                elif state == SEIRState.EXPOSED.value:
                    self.grid.days_exposed[y, x] += 1
                    if self.grid.days_exposed[y, x] >= params.incubation_days:
                        new_cells[y, x] = SEIRState.INFECTED.value
                        self.grid.days_infected[y, x] = 0
                
                elif state == SEIRState.INFECTED.value:
                    self.grid.days_infected[y, x] += 1
                    if self.grid.days_infected[y, x] >= params.recovery_days:
                        new_cells[y, x] = SEIRState.RECOVERED.value
        
        self.grid.cells = new_cells
        self.grid.day += 1
        self.history.append(self.grid.count_states())
    
    def reset(self):
        self.grid = SEIRGrid(self.grid.width, self.grid.height, self.grid.params)
        self.history = []
        self._init_infected()
    
    def get_r0(self) -> float:
        if len(self.history) < 2:
            return 0.0
        curr = self.history[-1]
        prev = self.history[-2]
        new_exposed = curr[SEIRState.EXPOSED] - prev[SEIRState.EXPOSED]
        new_recovered = curr[SEIRState.RECOVERED] - prev[SEIRState.RECOVERED]
        if new_recovered > 0:
            return max(0.0, new_exposed / new_recovered)
        return 0.0

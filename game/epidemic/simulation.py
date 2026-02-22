import numpy as np
from numba import njit
from game.epidemic.models import SEIRGrid, SEIRParams, SEIRState
from typing import List, Dict, Optional

@njit
def _step_numba(cells, days_exposed, days_infected, infection_rate, incubation_days, recovery_days, social_dist_neighbors):
    h, w = cells.shape
    new_cells = cells.copy()
    new_days_exposed = days_exposed.copy()
    new_days_infected = days_infected.copy()
    
    for y in range(h):
        for x in range(w):
            state = cells[y, x]
            
            if state == 0:
                neighbors = 0
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
                        if dx == 0 and dy == 0:
                            continue
                        nx = (x + dx) % w
                        ny = (y + dy) % h
                        if cells[ny, nx] == 2:
                            neighbors += 1
                effective = min(neighbors, social_dist_neighbors)
                if effective > 0:
                    prob = 1.0 - (1.0 - infection_rate) ** effective
                    if np.random.random() < prob:
                        new_cells[y, x] = 1
                        new_days_exposed[y, x] = 0
            
            elif state == 1:
                new_days_exposed[y, x] = days_exposed[y, x] + 1
                if new_days_exposed[y, x] >= incubation_days:
                    new_cells[y, x] = 2
                    new_days_infected[y, x] = 0
            
            elif state == 2:
                new_days_infected[y, x] = days_infected[y, x] + 1
                if new_days_infected[y, x] >= recovery_days:
                    new_cells[y, x] = 3
    
    return new_cells, new_days_exposed, new_days_infected


class EpidemicSimulation:
    def __init__(self, width: int, height: int, params: Optional[SEIRParams] = None, initial_infected: int = 5, use_numba: bool = True):
        self.grid = SEIRGrid(width, height, params)
        self.initial_infected = initial_infected
        self.social_distance_neighbors = 8
        self.history: List[Dict[SEIRState, int]] = []
        self.use_numba = use_numba
        self._init_infected()
        
        if use_numba:
            self._warmup_numba()
    
    def _warmup_numba(self):
        _ = _step_numba(
            self.grid.cells, self.grid.days_exposed, self.grid.days_infected,
            0.3, 5, 10, 8
        )
    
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
        if self.use_numba:
            self.grid.cells, self.grid.days_exposed, self.grid.days_infected = _step_numba(
                self.grid.cells,
                self.grid.days_exposed,
                self.grid.days_infected,
                self.grid.params.infection_rate,
                self.grid.params.incubation_days,
                self.grid.params.recovery_days,
                self.social_distance_neighbors
            )
        else:
            self._step_numpy()
        
        self.grid.day += 1
        self.history.append(self.grid.count_states())
    
    def _step_numpy(self):
        cells = self.grid.cells
        new_cells = cells.copy()
        params = self.grid.params
        
        shifts = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        infected_neighbors = np.zeros_like(cells, dtype=np.int8)
        for dy, dx in shifts[:self.social_distance_neighbors]:
            infected_neighbors += (np.roll(cells, (-dy, -dx), axis=(0, 1)) == SEIRState.INFECTED.value).astype(np.int8)
        
        susceptible_mask = cells == SEIRState.SUSCEPTIBLE.value
        infected_neighbor_mask = infected_neighbors > 0
        
        infection_prob = np.zeros_like(cells, dtype=np.float64)
        valid_mask = susceptible_mask & infected_neighbor_mask
        infection_prob[valid_mask] = 1 - (1 - params.infection_rate) ** infected_neighbors[valid_mask]
        random_vals = np.random.random(cells.shape)
        newly_exposed = susceptible_mask & (random_vals < infection_prob)
        new_cells[newly_exposed] = SEIRState.EXPOSED.value
        self.grid.days_exposed[newly_exposed] = 0
        
        exposed_mask = cells == SEIRState.EXPOSED.value
        self.grid.days_exposed[exposed_mask] += 1
        to_infected = exposed_mask & (self.grid.days_exposed >= params.incubation_days)
        new_cells[to_infected] = SEIRState.INFECTED.value
        self.grid.days_infected[to_infected] = 0
        
        infected_mask = cells == SEIRState.INFECTED.value
        self.grid.days_infected[infected_mask] += 1
        to_recovered = infected_mask & (self.grid.days_infected >= params.recovery_days)
        new_cells[to_recovered] = SEIRState.RECOVERED.value
        
        self.grid.cells = new_cells
    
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
    
    def is_ended(self) -> bool:
        counts = self.grid.count_states()
        return counts[SEIRState.INFECTED] == 0 and counts[SEIRState.EXPOSED] == 0
    
    def get_report(self) -> dict:
        counts = self.grid.count_states()
        total = self.grid.width * self.grid.height
        peak_infected = max((h[SEIRState.INFECTED] for h in self.history), default=0)
        peak_exposed = max((h[SEIRState.EXPOSED] for h in self.history), default=0)
        peak_infected_day = 0
        for i, h in enumerate(self.history):
            if h[SEIRState.INFECTED] == peak_infected:
                peak_infected_day = i + 1
                break
        return {
            "total_days": self.grid.day,
            "total_population": total,
            "final_susceptible": counts[SEIRState.SUSCEPTIBLE],
            "final_exposed": counts[SEIRState.EXPOSED],
            "final_infected": counts[SEIRState.INFECTED],
            "final_recovered": counts[SEIRState.RECOVERED],
            "infection_rate": round((total - counts[SEIRState.SUSCEPTIBLE]) / total * 100, 1),
            "peak_infected": peak_infected,
            "peak_exposed": peak_exposed,
            "peak_infected_day": peak_infected_day,
        }

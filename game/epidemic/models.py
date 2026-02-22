import numpy as np
from enum import IntEnum
from dataclasses import dataclass
from typing import Dict, Optional

class SEIRState(IntEnum):
    SUSCEPTIBLE = 0
    EXPOSED = 1
    INFECTED = 2
    RECOVERED = 3

@dataclass
class SEIRParams:
    infection_rate: float = 0.3
    incubation_days: int = 5
    recovery_days: int = 10
    initial_infected: int = 5

class SEIRGrid:
    def __init__(self, width: int, height: int, params: Optional[SEIRParams] = None):
        self.width = width
        self.height = height
        self.params = params or SEIRParams()
        self.cells = np.zeros((height, width), dtype=np.int8)
        self.days_infected = np.zeros((height, width), dtype=np.int16)
        self.days_exposed = np.zeros((height, width), dtype=np.int16)
        self.day = 0
    
    def infect(self, x: int, y: int):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.cells[y, x] = SEIRState.INFECTED.value
            self.days_infected[y, x] = 0
    
    def expose(self, x: int, y: int):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.cells[y, x] = SEIRState.EXPOSED.value
            self.days_exposed[y, x] = 0
    
    def count_states(self) -> Dict[SEIRState, int]:
        counts = {}
        for state in SEIRState:
            counts[state] = int(np.sum(self.cells == state.value))
        return counts
    
    def count_infected_neighbors(self, x: int, y: int) -> int:
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = (x + dx) % self.width, (y + dy) % self.height
                if self.cells[ny, nx] == SEIRState.INFECTED.value:
                    count += 1
        return count
    
    def to_dict(self) -> dict:
        counts = self.count_states()
        return {
            "width": self.width,
            "height": self.height,
            "cells": self.cells.tolist(),
            "day": self.day,
            "stats": {
                "susceptible": counts[SEIRState.SUSCEPTIBLE],
                "exposed": counts[SEIRState.EXPOSED],
                "infected": counts[SEIRState.INFECTED],
                "recovered": counts[SEIRState.RECOVERED],
            }
        }

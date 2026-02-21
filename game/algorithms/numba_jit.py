import numpy as np
from numba import njit
from game.algorithms.base import Algorithm
from game.grid import Grid

@njit
def _step_numba(cells, birth_list, survival_list):
    h, w = cells.shape
    new = cells.copy()
    
    for y in range(h):
        for x in range(w):
            neighbors = 0
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    if dy == 0 and dx == 0:
                        continue
                    nx = (x + dx) % w
                    ny = (y + dy) % h
                    neighbors += cells[ny, nx]
            
            alive = cells[y, x]
            if alive:
                result = 0
                for s in survival_list:
                    if neighbors == s:
                        result = 1
                        break
                new[y, x] = result
            else:
                result = 0
                for b in birth_list:
                    if neighbors == b:
                        result = 1
                        break
                new[y, x] = result
    
    return new

class NumbaJITAlgorithm(Algorithm):
    name = "Numba JIT"
    description = "使用Numba将Python循环编译为机器码"
    
    def step(self, grid: Grid) -> None:
        birth_list = tuple(sorted(int(b) for b in grid.rules.birth))
        survival_list = tuple(sorted(int(s) for s in grid.rules.survival))
        
        grid.cells = _step_numba(grid.cells, birth_list, survival_list)
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "Numba JIT",
            "description": "将Python循环编译为本地机器码，消除解释器开销",
            "code": "@njit\ndef step(cells):\n  for y in range(h):\n    ...",
            "complexity": "O(n*m) 编译后接近C性能",
            "steps": []
        }

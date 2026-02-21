import numpy as np
from game.algorithms.base import Algorithm
from game.grid import Grid

class NumpyVectorizedAlgorithm(Algorithm):
    name = "NumPy Vectorized"
    description = "使用np.roll一次计算所有邻居"
    
    def step(self, grid: Grid) -> None:
        cells = grid.cells
        
        shifts = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),          (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]
        
        neighbors = np.zeros_like(cells)
        for dy, dx in shifts:
            neighbors += np.roll(cells, (dy, dx), axis=(0, 1))
        
        birth = (cells == 0) & (neighbors == 3)
        survive = (cells == 1) & ((neighbors == 2) | (neighbors == 3))
        
        grid.cells = (birth | survive).astype(np.int8)
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "NumPy 向量化",
            "description": "使用np.roll对数组进行8方向滚动，一次计算所有邻居",
            "code": "neighbors = sum(np.roll(cells, d, axis=a) for d, a in shifts)",
            "complexity": "O(n*m) 但使用C级循环",
            "steps": []
        }

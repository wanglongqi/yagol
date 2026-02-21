import numpy as np
from scipy.signal import convolve2d
from game.algorithms.base import Algorithm
from game.grid import Grid

class ScipyConvolutionAlgorithm(Algorithm):
    name = "SciPy Convolution"
    description = "使用scipy卷积核计算邻居数"
    
    KERNEL = np.array([
        [1, 1, 1],
        [1, 0, 1],
        [1, 1, 1]
    ])
    
    def step(self, grid: Grid) -> None:
        cells = grid.cells
        
        neighbors = convolve2d(cells, self.KERNEL, mode='same', boundary='wrap')
        
        birth = (cells == 0) & (neighbors == 3)
        survive = (cells == 1) & ((neighbors == 2) | (neighbors == 3))
        
        grid.cells = (birth | survive).astype(np.int8)
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "SciPy 卷积",
            "description": "3x3卷积核在grid上滑动，自动计算滑动窗口内1的数量",
            "code": "neighbors = convolve2d(cells, kernel, boundary='wrap')",
            "complexity": "O(n*m) 高度优化C代码",
            "steps": []
        }

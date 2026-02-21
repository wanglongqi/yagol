import numpy as np
from game.algorithms.base import Algorithm
from game.grid import Grid

class SparseAlgorithm(Algorithm):
    name = "Sparse Matrix"
    description = "只存储和计算活细胞及其邻居"
    
    def step(self, grid: Grid) -> None:
        cells = grid.cells
        h, w = grid.height, grid.width
        
        live_cells = set()
        for y in range(h):
            for x in range(w):
                if cells[y, x]:
                    live_cells.add((x, y))
        
        new_cells = np.zeros_like(cells)
        checked = set()
        
        for x, y in live_cells:
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    nx, ny = (x + dx) % w, (y + dy) % h
                    
                    if (nx, ny) in checked:
                        continue
                    checked.add((nx, ny))
                    
                    neighbors = 0
                    for ndy in [-1, 0, 1]:
                        for ndx in [-1, 0, 1]:
                            if ndy == 0 and ndx == 0:
                                continue
                            nnx, nny = (nx + ndx) % w, (ny + ndy) % h
                            neighbors += cells[nny, nnx]
                    
                    alive = cells[ny, nx]
                    if alive:
                        new_cells[ny, nx] = 1 if neighbors in grid.rules.survival else 0
                    else:
                        new_cells[ny, nx] = 1 if neighbors in grid.rules.birth else 0
        
        grid.cells = new_cells
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "稀疏矩阵",
            "description": "只遍历活细胞及其8邻域，适合稀疏pattern",
            "code": "for cell in live_cells:\n  check_neighbors(cell)",
            "complexity": "O(k*9) k=活细胞数",
            "steps": []
        }

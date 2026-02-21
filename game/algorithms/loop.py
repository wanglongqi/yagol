from game.algorithms.base import Algorithm
from game.grid import Grid

class LoopAlgorithm(Algorithm):
    name = "Python Loop"
    description = "遍历每个细胞，逐一计数8个邻居"
    
    def step(self, grid: Grid) -> None:
        new_cells = grid.cells.copy()
        h, w = grid.height, grid.width
        
        for y in range(h):
            for x in range(w):
                neighbors = 0
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = (x + dx) % w, (y + dy) % h
                        neighbors += grid.cells[ny, nx]
                
                alive = grid.cells[y, x]
                if alive:
                    new_cells[y, x] = 1 if neighbors in grid.rules.survival else 0
                else:
                    new_cells[y, x] = 1 if neighbors in grid.rules.birth else 0
        
        grid.cells = new_cells
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "Python 循环",
            "description": "双重for循环遍历每个细胞，手动计数8个邻居",
            "code": "for y in range(height):\n  for x in range(width):\n    neighbors = count_neighbors(x, y)",
            "complexity": "O(n*m) 每步",
            "steps": []
        }

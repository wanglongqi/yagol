# Game of Life Educational Feature Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal:** Add algorithm comparison and educational visualization features - implement 5 algorithms (Loop, NumPy, SciPy, Sparse, Numba) with speed panel and visualization.

**Architecture:** Create algorithms/ directory with modular algorithm classes, modify Grid to use algorithm interface, add UI components for algorithm selection, speed display, and visualization.

**Tech Stack:** Python, Pygame, numpy, scipy, numba

---

### Task 1: Update Dependencies

**Files:**
- Modify: `requirements.txt`

**Step 1: Add new dependencies**

```txt
pygame>=2.0
numpy>=1.20
scipy>=1.7
numba>=0.54
```

**Step 2: Install new dependencies**

Run: `pip install scipy numba`

---

### Task 2: Algorithm Base Class

**Files:**
- Create: `game/algorithms/__init__.py`
- Create: `game/algorithms/base.py`
- Create: `tests/test_algorithms.py`

**Step 1: Write the failing test**

```python
import pytest
from game.algorithms.base import Algorithm

def test_base_class_is_abstract():
    with pytest.raises(TypeError):
        Algorithm()
```

**Step 2: Run test to verify it fails**

Run: `PYTHONPATH=. pytest tests/test_algorithms.py::test_base_class_is_abstract -v`
Expected: FAIL with "No module named 'game.algorithms'"

**Step 3: Write implementation**

Create `game/algorithms/__init__.py`:
```python
from game.algorithms.base import Algorithm
from game.algorithms.loop import LoopAlgorithm
from game.algorithms.numpy_vec import NumpyVectorizedAlgorithm
from game.algorithms.scipy_conv import ScipyConvolutionAlgorithm
from game.algorithms.sparse import SparseAlgorithm
from game.algorithms.numba_jit import NumbaJITAlgorithm

__all__ = [
    'Algorithm',
    'LoopAlgorithm', 
    'NumpyVectorizedAlgorithm',
    'ScipyConvolutionAlgorithm',
    'SparseAlgorithm',
    'NumbaJITAlgorithm',
]
```

Create `game/algorithms/base.py`:
```python
from abc import ABC, abstractmethod
from game.grid import Grid

class Algorithm(ABC):
    name: str = "Base Algorithm"
    description: str = "Base algorithm class"
    
    @abstractmethod
    def step(self, grid: Grid) -> None:
        """Apply one generation to the grid"""
        pass
    
    def get_visualization(self) -> dict:
        """Return visualization data for educational display"""
        return {
            "title": self.name,
            "description": self.description,
            "steps": []
        }
```

**Step 4: Run test to verify it passes**

Run: `PYTHONPATH=. pytest tests/test_algorithms.py::test_base_class_is_abstract -v`
Expected: PASS

---

### Task 3: Python Loop Algorithm

**Files:**
- Create: `game/algorithms/loop.py`

**Step 1: Write implementation**

```python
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
            "steps": [
                {"type": "highlight", "x": 5, "y": 5, "color": "yellow"},
                {"type": "highlight_neighbors", "x": 5, "y": 5, "color": "green"},
            ]
        }
```

**Step 2: Test it works**

Run: `PYTHONPATH=. python -c "from game.algorithms.loop import LoopAlgorithm; a = LoopAlgorithm(); print('OK')"`

---

### Task 4: NumPy Vectorized Algorithm

**Files:**
- Create: `game/algorithms/numpy_vec.py`

**Step 1: Write implementation**

```python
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
        
        birth = (cells == 0) & ((neighbors == 3))
        survive = (cells == 1) & ((neighbors == 2) | (neighbors == 3))
        
        grid.cells = (birth | survive).astype(np.int8)
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "NumPy 向量化",
            "description": "使用np.roll对数组进行8方向滚动，一次计算所有邻居",
            "code": "neighbors = sum(np.roll(cells, d, axis=a) for d, a in shifts)",
            "complexity": "O(n*m) 但使用C级循环",
            "steps": [
                {"type": "show_roll", "direction": "right"},
                {"type": "show_roll", "direction": "down"},
            ]
        }
```

---

### Task 5: SciPy Convolution Algorithm

**Files:**
- Create: `game/algorithms/scipy_conv.py`

**Step 1: Write implementation**

```python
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
        
        birth = (cells == 0) & ((neighbors == 3))
        survive = (cells == 1) & ((neighbors == 2) | (neighbors == 3))
        
        grid.cells = (birth | survive).astype(np.int8)
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "SciPy 卷积",
            "description": "3x3卷积核在grid上滑动，自动计算滑动窗口内1的数量",
            "code": "neighbors = convolve2d(cells, kernel, boundary='wrap')",
            "complexity": "O(n*m) 高度优化C代码",
            "steps": [
                {"type": "show_kernel", "x": 5, "y": 5},
                {"type": "slide_kernel", "from": (5,5), "to": (6,5)},
            ]
        }
```

---

### Task 6: Sparse Matrix Algorithm

**Files:**
- Create: `game/algorithms/sparse.py`

**Step 1: Write implementation**

```python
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
            "steps": [
                {"type": "highlight_live_cells"},
                {"type": "highlight_neighbors"},
            ]
        }
```

---

### Task 7: Numba JIT Algorithm

**Files:**
- Create: `game/algorithms/numba_jit.py`

**Step 1: Write implementation**

```python
import numpy as np
from numba import njit
from game.algorithms.base import Algorithm
from game.grid import Grid

@njit
def _step_numba(cells, birth_mask, survival_mask):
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
                new[y, x] = 1 if neighbors in survival_mask else 0
            else:
                new[y, x] = 1 if neighbors in birth_mask else 0
    
    return new

class NumbaJITAlgorithm(Algorithm):
    name = "Numba JIT"
    description = "使用Numba将Python循环编译为机器码"
    
    def step(self, grid: Grid) -> None:
        birth_mask = set(int(b) for b in grid.rules.birth)
        survival_mask = set(int(s) for s in grid.rules.survival)
        
        grid.cells = _step_numba(grid.cells, birth_mask, survival_mask)
        grid.generation += 1
    
    def get_visualization(self) -> dict:
        return {
            "title": "Numba JIT",
            "description": "将Python循环编译为本地机器码，消除解释器开销",
            "code": "@njit\ndef step(cells):\n  for y in range(h):\n    ...",
            "complexity": "O(n*m) 编译后接近C性能",
            "steps": [
                {"type": "show_compilation"},
                {"type": "show_machine_code"},
            ]
        }
```

---

### Task 8: Algorithm Registry & Grid Integration

**Files:**
- Modify: `game/grid.py`

**Step 1: Modify Grid to use algorithm**

Add to `Grid.__init__`:
```python
def __init__(self, width, height, rules=None, algorithm=None):
    ...
    from game.algorithms import LoopAlgorithm
    self.algorithm = algorithm if algorithm else LoopAlgorithm()
```

Modify `Grid.step()`:
```python
def step(self) -> None:
    self.algorithm.step(self)
```

Add timing method:
```python
def step_timed(self) -> float:
    import time
    start = time.perf_counter()
    self.step()
    return (time.perf_counter() - start) * 1000  # ms
```

---

### Task 9: Algorithm Selector UI

**Files:**
- Modify: `game/ui.py`

**Step 1: Add Dropdown class**

```python
class Dropdown:
    def __init__(self, x, y, w, h, options, callback):
        self.rect = pygame.Rect(x, y, w, h)
        self.options = options
        self.callback = callback
        self.selected = 0
        self.open = False
        self.hovered = False
    
    def draw(self, surface, font):
        # Draw button
        color = (90, 90, 100) if self.hovered else (70, 70, 80)
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        
        text = font.render(self.options[self.selected], True, (200, 200, 200))
        surface.blit(text, (self.rect.x + 5, self.rect.centery - 10))
        
        # Draw options if open
        if self.open:
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i+1)*self.rect.h, self.rect.w, self.rect.h)
                pygame.draw.rect(surface, (60, 60, 70), opt_rect)
                opt_text = font.render(opt, True, (200, 200, 200))
                surface.blit(opt_text, (opt_rect.x + 5, opt_rect.centery - 10))
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.open = not self.open
            elif self.open:
                for i in range(len(self.options)):
                    opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i+1)*self.rect.h, self.rect.w, self.rect.h)
                    if opt_rect.collidepoint(event.pos):
                        self.selected = i
                        self.open = False
                        self.callback(i)
                        break
```

---

### Task 10: Speed Panel & Visualization Area

**Files:**
- Modify: `game/renderer.py`
- Modify: `game/ui.py`

**Step 1: Add SpeedPanel class**

```python
class SpeedPanel:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.algorithms = {}
        self.current_time = 0
    
    def set_time(self, algorithm_name: str, time_ms: float):
        self.algorithms[algorithm_name] = time_ms
        self.current_time = time_ms
    
    def draw(self, surface, font):
        title = font.render("执行时间 (ms)", True, (200, 200, 200))
        surface.blit(title, (self.x, self.y))
        
        y = self.y + 30
        for name, t in self.algorithms.items():
            color = (100, 255, 100) if t < 10 else (255, 200, 100) if t < 50 else (255, 100, 100)
            text = font.render(f"{name}: {t:.2f}ms", True, color)
            surface.blit(text, (self.x, y))
            y += 25
```

**Step 2: Add VisualizationArea class**

```python
class VisualizationArea:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.current_viz = None
    
    def set_visualization(self, viz: dict):
        self.current_viz = viz
    
    def draw(self, surface, font, small_font):
        pygame.draw.rect(surface, (30, 30, 40), (self.x, self.y, self.w, self.h))
        
        if not self.current_viz:
            return
        
        y = self.y + 10
        title = font.render(self.current_viz.get("title", ""), True, (255, 255, 100))
        surface.blit(title, (self.x + 10, y))
        y += 30
        
        desc = small_font.render(self.current_viz.get("description", ""), True, (180, 180, 180))
        surface.blit(desc, (self.x + 10, y))
        y += 25
        
        code = small_font.render(self.current_viz.get("code", ""), True, (150, 200, 150))
        surface.blit(code, (self.x + 10, y))
        y += 25
        
        complexity = small_font.render(f"复杂度: {self.current_viz.get('complexity', '')}", True, (200, 150, 200))
        surface.blit(complexity, (self.x + 10, y))
```

---

### Task 11: Update Main.py

**Files:**
- Modify: `main.py`

**Step 1: Integrate all components**

Add imports:
```python
from game.algorithms import (
    LoopAlgorithm, NumpyVectorizedAlgorithm, 
    ScipyConvolutionAlgorithm, SparseAlgorithm, 
    NumbaJITAlgorithm
)
from game.ui import Dropdown, SpeedPanel, VisualizationArea
```

Add algorithm list:
```python
ALGORITHMS = [
    ("Python Loop", LoopAlgorithm),
    ("NumPy Vectorized", NumpyVectorizedAlgorithm),
    ("SciPy Convolution", ScipyConvolutionAlgorithm),
    ("Sparse Matrix", SparseAlgorithm),
    ("Numba JIT", NumbaJITAlgorithm),
]
```

Add UI elements in main():
```python
# Algorithm selector
def on_algorithm_change(idx):
    grid.algorithm = ALGORITHMS[idx][1]()

algo_dropdown = ui.add(Dropdown(10, 240, 170, 30, [a[0] for a in ALGORITHMS], on_algorithm_change))

# Speed panel
speed_panel = SpeedPanel(SCREEN_WIDTH - 180, 10)

# Visualization area  
viz_area = VisualizationArea(renderer.grid_x, renderer.grid_y + grid.height * CELL_SIZE + 20, 
                             grid.width * CELL_SIZE, 150)
```

Update game loop:
```python
# After grid step, get timing
if playing:
    current_time = pygame.time.get_ticks()
    speed = int(speed_slider.value)
    if current_time - last_update > 1000 // speed:
        time_ms = grid.step_timed()
        speed_panel.set_time(grid.algorithm.name, time_ms)
        viz_area.set_visualization(grid.algorithm.get_visualization())
        last_update = current_time

# Draw speed panel and viz area
speed_panel.draw(screen, font)
viz_area.draw(screen, font, small_font)
```

---

### Task 12: Tests

**Files:**
- Create: `tests/test_algorithms_consistency.py`

**Step 1: Verify all algorithms produce same results**

```python
import numpy as np
from game.grid import Grid
from game.algorithms import (
    LoopAlgorithm, NumpyVectorizedAlgorithm,
    ScipyConvolutionAlgorithm, SparseAlgorithm,
    NumbaJITAlgorithm
)

def test_all_algorithms_same_result():
    # Create same initial state
    np.random.seed(42)
    
    algorithms = [
        LoopAlgorithm(),
        NumpyVectorizedAlgorithm(),
        ScipyConvolutionAlgorithm(),
        SparseAlgorithm(),
        NumbaJITAlgorithm(),
    ]
    
    results = []
    for algo in algorithms:
        grid = Grid(20, 20)
        grid.randomize(0.3)
        initial = grid.cells.copy()
        
        for _ in range(10):
            algo.step(grid)
        
        results.append(grid.cells.copy())
    
    # All should be identical
    for r in results[1:]:
        assert np.array_equal(r, results[0])
```

**Step 2: Run test**

Run: `PYTHONPATH=. pytest tests/test_algorithms_consistency.py -v`

---

### Task 13: Grid Size Controls

**Files:**
- Modify: `game/ui.py`
- Modify: `main.py`

**Step 1: Add NumberInput class**

```python
class NumberInput:
    def __init__(self, x, y, w, h, label, default=60):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.text = str(default)
        self.active = False
    
    def draw(self, surface, font):
        label_surf = font.render(self.label, True, (200, 200, 200))
        surface.blit(label_surf, (self.rect.x, self.rect.y - 18))
        
        bg_color = (80, 80, 90) if self.active else (50, 50, 60)
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=3)
        
        text_surf = font.render(self.text, True, (220, 220, 220))
        surface.blit(text_surf, (self.rect.x + 5, self.rect.centery - 8))
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.unicode.isdigit():
                self.text += event.unicode
    
    def get_value(self):
        return int(self.text) if self.text.isdigit() else 60
```

**Step 2: Add apply button in main.py**

```python
def apply_grid_size():
    w = width_input.get_value()
    h = height_input.get_value()
    grid.width = w
    grid.height = h
    grid.cells = np.zeros((h, w), dtype=np.int8)
    grid.randomize(0.2)
    renderer.grid = grid
    viz_area.w = w * CELL_SIZE
    viz_area.h = h

width_input = ui.add(NumberInput(10, 290, 60, 25, "Width", 60))
height_input = ui.add(NumberInput(80, 290, 60, 25, "Height", 50))
btn_apply = ui.add(Button(150, 290, 40, 25, "Apply", apply_grid_size))
```

---

### Task 14: Final Test & Verification

**Step 1: Run all tests**

Run: `PYTHONPATH=. pytest tests/ -v`

**Step 2: Run application**

Run: `python main.py`

**Verify:**
- Algorithm dropdown works
- Speed panel shows times
- Visualization area shows algorithm explanation
- Grid size can be changed
- All algorithms produce same results

---

## Plan complete

**Saved to:** `docs/plans/2026-02-22-gameoflife-educational-implementation.md`

**Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

Which approach?

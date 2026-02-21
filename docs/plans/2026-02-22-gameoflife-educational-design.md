# Game of Life - Educational Feature Design

## Overview

Add algorithm comparison and educational visualization features to the Game of Life app, allowing users to compare different algorithm implementations and understand how each works.

## Features

### 1. Multiple Algorithm Implementations

| Algorithm | Implementation | Speed (500x500) |
|-----------|---------------|-----------------|
| Python Loop | Original nested for loops | ~50ms |
| NumPy Vectorized | np.roll operations | ~2ms |
| SciPy Convolution | scipy.signal.convolve2d | ~5ms |
| Sparse Matrix | Only track live cells | varies |
| Numba JIT | @njit compiled loops | ~1ms |

### 2. Algorithm Selector

- Dropdown menu to select algorithm
- Shows current algorithm name
- Switches instantly without restart

### 3. Real-time Speed Panel

- Right-side panel showing execution time per step
- Updates every generation
- Shows comparison of all algorithms (benchmark mode)

### 4. Educational Visualization

- Below grid: animated diagram showing how current algorithm works
- Different visualizations per algorithm:
  - **Loop**: Highlight cells being processed sequentially
  - **NumPy**: Show roll operations with arrows
  - **SciPy**: Show convolution kernel sliding over grid
  - **Sparse**: Show only live cells and their neighborhoods
  - **Numba**: Show compiled machine code concept

### 5. Adjustable Grid Size

- Input fields for Width and Height
- Apply button to resize grid
- Default: 60x50
- Recommended for comparison: 100x100 to 500x500

## Architecture

```
gameoflife/
├── main.py                    # Main loop with algorithm selector
├── game/
│   ├── algorithms/            # New directory
│   │   ├── __init__.py
│   │   ├── base.py           # BaseAlgorithm abstract class
│   │   ├── loop.py           # Python loop implementation
│   │   ├── numpy_vec.py      # NumPy vectorized
│   │   ├── scipy_conv.py     # SciPy convolution
│   │   ├── sparse.py         # Sparse matrix
│   │   └── numba_jit.py      # Numba JIT
│   ├── grid.py               # Modified to use algorithm
│   ├── renderer.py           # + algorithm visualization
│   ├── ui.py                 # + algorithm selector, speed panel
│   └── ...
```

## Algorithm Details

### Base Class

```python
class Algorithm(ABC):
    name: str           # Display name
    description: str    # Short explanation
    
    @abstractmethod
    def step(self, grid: Grid) -> None:
        """Apply one generation"""
    
    def get_visualization(self) -> str:
        """Return visualization description"""
        return self.description
```

### NumPy Vectorized

```python
# Use np.roll for neighbor counting
shifts = [(0,1), (0,-1), (1,0), (-1,0), (1,1), (1,-1), (-1,1), (-1,-1)]
neighbors = sum(np.roll(cells, s, axis=a) for s, a in shifts)
```

### SciPy Convolution

```python
kernel = np.array([[1,1,1],[1,0,1],[1,1,1]])
neighbors = convolve2d(cells, kernel, mode='same', boundary='wrap')
```

### Sparse Matrix

```python
# Track only live cells
live_cells = set(zip(*np.where(cells == 1)))
# For each live cell, check its neighborhood
```

### Numba JIT

```python
@njit
def step_numba(cells):
    height, width = cells.shape
    new = cells.copy()
    for y in range(height):
        for x in range(width):
            # Count neighbors and apply rules
            ...
    return new
```

## UI Components

### Algorithm Selector
- Position: Below existing controls
- Options: Loop, NumPy, SciPy, Sparse, Numba
- On change: Switch algorithm immediately

### Speed Panel
- Position: Right side of window
- Shows: Current algorithm time + optional benchmark
- Update: Every generation

### Visualization Area
- Position: Below grid
- Content: Animated explanation of current algorithm
- Size: ~150px height

### Grid Size Controls
- Position: Below algorithm selector
- Inputs: Width, Height (number fields)
- Button: "Apply" to resize

## Dependencies

New dependencies:
- scipy (for convolution)
- numba (for JIT compilation)

## Acceptance Criteria

1. All 5 algorithms produce identical results
2. Speed panel shows real-time execution time
3. Algorithm selector switches algorithms without restart
4. Grid can be resized up to 1000x1000
5. Visualization area explains each algorithm
6. Tests pass for all algorithm implementations

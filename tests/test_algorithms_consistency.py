import numpy as np
from game.grid import Grid
from game.algorithms import (
    LoopAlgorithm, NumpyVectorizedAlgorithm,
    ScipyConvolutionAlgorithm, SparseAlgorithm,
    NumbaJITAlgorithm
)

def test_all_algorithms_same_result():
    np.random.seed(42)
    
    algorithms = [
        LoopAlgorithm(),
        NumpyVectorizedAlgorithm(),
        ScipyConvolutionAlgorithm(),
        SparseAlgorithm(),
        NumbaJITAlgorithm(),
    ]
    
    grid_template = Grid(20, 20)
    grid_template.randomize(0.3)
    initial_state = grid_template.cells.copy()
    
    results = []
    for algo in algorithms:
        grid = Grid(20, 20)
        grid.cells = initial_state.copy()
        
        for _ in range(10):
            algo.step(grid)
        
        results.append(grid.cells.copy())
    
    for i, r in enumerate(results[1:]):
        assert np.array_equal(r, results[0]), f"Algorithm {i+1} differs from algorithm 0"

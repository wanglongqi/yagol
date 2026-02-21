import pytest
import numpy as np
from game.grid import Grid
from game.rules import Rules

def test_create_empty_grid():
    g = Grid(10, 10)
    assert g.width == 10
    assert g.height == 10
    assert g.cells.shape == (10, 10)
    assert g.cells.sum() == 0

def test_set_cell():
    g = Grid(5, 5)
    g.set_cell(2, 3, 1)
    assert g.cells[3, 2] == 1
    assert g.get_cell(2, 3) == 1

def test_toggle_cell():
    g = Grid(5, 5)
    g.toggle_cell(2, 2)
    assert g.cells[2, 2] == 1
    g.toggle_cell(2, 2)
    assert g.cells[2, 2] == 0

def test_count_neighbors():
    g = Grid(5, 5)
    g.set_cell(2, 2, 1)
    g.set_cell(3, 2, 1)
    g.set_cell(2, 3, 1)
    assert g.count_neighbors(2, 2) == 2

def test_step_conway():
    g = Grid(5, 5)
    g.set_cell(2, 2, 1)
    g.set_cell(3, 2, 1)
    g.set_cell(2, 3, 1)
    g.set_cell(3, 3, 1)
    g.step()
    assert g.cells[2, 2] == 1
    assert g.cells[3, 2] == 1
    assert g.cells[2, 3] == 1
    assert g.cells[3, 3] == 1

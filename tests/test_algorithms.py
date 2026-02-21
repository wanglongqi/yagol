import pytest
from game.algorithms.base import Algorithm

def test_base_class_is_abstract():
    with pytest.raises(TypeError):
        Algorithm()

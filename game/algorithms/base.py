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

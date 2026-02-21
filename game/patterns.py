import json
import os
from pathlib import Path

PATTERNS_DIR = Path("patterns")

class PatternManager:
    def __init__(self, patterns_dir=PATTERNS_DIR):
        self.patterns_dir = patterns_dir
        self.patterns_dir.mkdir(exist_ok=True)

    def save_pattern(self, name, grid):
        cells = []
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.cells[y, x]:
                    cells.append([x, y])
        
        data = {
            "name": name,
            "version": "1.0",
            "rules": {
                "birth": list(map(int, sorted(grid.rules.birth))),
                "survival": list(map(int, sorted(grid.rules.survival)))
            },
            "grid_size": [grid.width, grid.height],
            "cells": cells
        }
        
        filename = self.patterns_dir / f"{name.replace(' ', '_').lower()}.json"
        with open(filename, "w") as f:
            json.dump(data, f, indent=2)
        return filename

    def load_pattern(self, filepath):
        with open(filepath, "r") as f:
            data = json.load(f)
        return data

    def list_patterns(self):
        return list(self.patterns_dir.glob("*.json"))

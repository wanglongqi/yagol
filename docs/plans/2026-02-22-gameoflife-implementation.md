# Game of Life Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Python + Pygame Game of Life app with customizable rules, interactive editing, and pattern save/load.

**Architecture:** Modular structure with separate files for game logic, rendering, UI, and pattern management. Uses numpy for efficient grid storage.

**Tech Stack:** Python, Pygame, numpy

---

### Task 1: Project Setup & Dependencies

**Files:**
- Create: `requirements.txt`
- Create: `main.py`

**Step 1: Create requirements.txt**

```txt
pygame>=2.0
numpy>=1.20
```

**Step 2: Install dependencies**

Run: `pip install -r requirements.txt`

**Step 3: Create main.py with minimal stub**

```python
import pygame
import numpy as np

def main():
    pygame.init()
    print("Game of Life initialized")
    pygame.quit()

if __name__ == "__main__":
    main()
```

**Step 4: Test it runs**

Run: `python main.py`
Expected: Prints "Game of Life initialized" and exits cleanly

---

### Task 2: Rules Class

**Files:**
- Create: `game/rules.py`
- Create: `tests/test_rules.py`

**Step 1: Write the failing test**

```python
import pytest
from game.rules import Rules

def test_default_conway_rules():
    r = Rules()
    assert 3 in r.birth
    assert 2 in r.survival
    assert 3 in r.survival
    assert r.to_string() == "B3/S23"

def test_custom_rules():
    r = Rules(birth={3, 6}, survival={2, 3, 8})
    assert r.to_string() == "B36/S238"

def test_parse_rules():
    r = Rules.from_string("B36/S23")
    assert 3 in r.birth
    assert 6 in r.birth
    assert 2 in r.survival
    assert 3 in r.survival

def test_preset_rules():
    r = Rules.preset("highlife")
    assert r.to_string() == "B36/S23"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_rules.py -v`
Expected: FAIL with "No module named 'game.rules'"

**Step 3: Write minimal implementation**

```python
class Rules:
    PRESETS = {
        "conway": ({"3"}, {"2", "3"}),
        "highlife": ({"3", "6"}, {"2", "3"}),
        "daynight": ({"3", "6", "7", "8"}, {"3", "4", "6", "7", "8"}),
        "gnarl": ({"1"}, {"1"}),
    }

    def __init__(self, birth=None, survival=None):
        self.birth = birth if birth is not None else {"3"}
        self.survival = survival if survival is not None else {"2", "3"}

    def to_string(self):
        b = "".join(sorted(self.birth))
        s = "".join(sorted(self.survival))
        return f"B{b}/S{s}"

    @classmethod
    def from_string(cls, rule_str):
        parts = rule_str.upper().split("/")
        birth = set(parts[0].replace("B", "")) if len(parts) > 0 else {"3"}
        survival = set(parts[1].replace("S", "")) if len(parts) > 1 else {"2", "3"}
        return cls(birth=birth, survival=survival)

    @classmethod
    def preset(cls, name):
        if name not in cls.PRESETS:
            raise ValueError(f"Unknown preset: {name}")
        birth, survival = cls.PRESETS[name]
        return cls(birth=birth, survival=survival)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_rules.py -v`
Expected: PASS

---

### Task 3: Game Grid Logic

**Files:**
- Create: `game/grid.py`
- Modify: `tests/test_rules.py` (add new tests)
- Create: `tests/test_grid.py`

**Step 1: Write the failing test**

```python
import pytest
import numpy as np
from game.grid import Grid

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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_grid.py -v`
Expected: FAIL with "No module named 'game.grid'"

**Step 3: Write minimal implementation**

```python
import numpy as np
from game.rules import Rules

class Grid:
    def __init__(self, width, height, rules=None):
        self.width = width
        self.height = height
        self.cells = np.zeros((height, width), dtype=np.int8)
        self.rules = rules if rules else Rules()
        self.generation = 0

    def get_cell(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.cells[y, x]
        return 0

    def set_cell(self, x, y, value):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.cells[y, x] = value

    def toggle_cell(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.cells[y, x] = 1 - self.cells[y, x]

    def count_neighbors(self, x, y):
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = (x + dx) % self.width, (y + dy) % self.height
                count += self.cells[ny, nx]
        return count

    def step(self):
        new_cells = np.zeros_like(self.cells)
        for y in range(self.height):
            for x in range(self.width):
                neighbors = self.count_neighbors(x, y)
                alive = self.cells[y, x]
                if alive:
                    new_cells[y, x] = 1 if neighbors in self.rules.survival else 0
                else:
                    new_cells[y, x] = 1 if neighbors in self.rules.birth else 0
        self.cells = new_cells
        self.generation += 1

    def randomize(self, density=0.2):
        self.cells = (np.random.random((self.height, self.width)) < density).astype(np.int8)
        self.generation = 0

    def clear(self):
        self.cells = np.zeros((self.height, self.width), dtype=np.int8)
        self.generation = 0
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_grid.py -v`
Expected: PASS

---

### Task 4: Renderer

**Files:**
- Create: `game/renderer.py`

**Step 1: Write the renderer module**

```python
import pygame

class Renderer:
    COLORS = {
        "background": (20, 20, 30),
        "grid": (40, 40, 50),
        "cell_alive": (100, 200, 100),
        "cell_dead": (30, 30, 40),
        "panel": (50, 50, 60),
        "text": (200, 200, 200),
        "button": (70, 70, 80),
        "button_hover": (90, 90, 100),
    }

    def __init__(self, screen, grid, cell_size=10):
        self.screen = screen
        self.grid = grid
        self.cell_size = cell_size
        self.panel_width = 200
        self.grid_x = self.panel_width + 20
        self.grid_y = 20

    def render(self):
        self.screen.fill(self.COLORS["background"])
        self._draw_grid()
        pygame.display.flip()

    def _draw_grid(self):
        cell_size = self.cell_size
        width = self.grid.width
        height = self.grid.height

        for y in range(height):
            for x in range(width):
                px = self.grid_x + x * cell_size
                py = self.grid_y + y * cell_size
                color = self.COLORS["cell_alive"] if self.grid.cells[y, x] else self.COLORS["cell_dead"]
                pygame.draw.rect(self.screen, color, (px, py, cell_size - 1, cell_size - 1))

    def grid_to_screen(self, screen_x, screen_y):
        x = (screen_x - self.grid_x) // self.cell_size
        y = (screen_y - self.grid_y) // self.cell_size
        return x, y

    def screen_to_grid(self, x, y):
        screen_x = self.grid_x + x * self.cell_size
        screen_y = self.grid_y + y * self.cell_size
        return screen_x, screen_y
```

---

### Task 5: UI Controls

**Files:**
- Create: `game/ui.py`

**Step 1: Write the UI module**

```python
import pygame

class Button:
    def __init__(self, x, y, w, h, text, callback):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.callback = callback
        self.hovered = False

    def draw(self, surface, font):
        color = (90, 90, 100) if self.hovered else (70, 70, 80)
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        text_surf = font.render(self.text, True, (200, 200, 200))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.callback()


class Slider:
    def __init__(self, x, y, w, h, min_val, max_val, value, label):
        self.rect = pygame.Rect(x, y, w, h)
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.label = label
        self.dragging = False

    def draw(self, surface, font):
        label_surf = font.render(f"{self.label}: {int(self.value)}", True, (200, 200, 200))
        surface.blit(label_surf, (self.rect.x, self.rect.y - 20))
        pygame.draw.rect(surface, (50, 50, 60), self.rect, border_radius=3)
        knob_x = self.rect.x + (self.value - self.min_val) / (self.max_val - self.min_val) * self.rect.width
        pygame.draw.circle(surface, (150, 150, 150), (knob_x, self.rect.centery), 8)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            rel_x = event.pos[0] - self.rect.x
            self.value = self.min_val + max(0, min(rel_x, self.rect.width)) / self.rect.width * (self.max_val - self.min_val)


class TextInput:
    def __init__(self, x, y, w, h, label, default=""):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.text = default
        self.active = False

    def draw(self, surface, font):
        label_surf = font.render(self.label, True, (200, 200, 200))
        surface.blit(label_surf, (self.rect.x, self.rect.y - 20))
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
            elif event.unicode.isalnum() or event.unicode in "/BS":
                self.text += event.unicode


class UIManager:
    def __init__(self, x, y):
        self.elements = []
        self.x = x
        self.y = y

    def add(self, element):
        self.elements.append(element)
        return element

    def draw(self, surface, font):
        for el in self.elements:
            el.draw(surface, font)

    def handle_event(self, event):
        for el in self.elements:
            el.handle_event(event)
```

---

### Task 6: Pattern Save/Load

**Files:**
- Create: `game/patterns.py`

**Step 1: Write the patterns module**

```python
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
```

---

### Task 7: Main Game Loop

**Files:**
- Modify: `main.py`

**Step 1: Write the complete main.py**

```python
import pygame
import numpy as np
from game.grid import Grid
from game.rules import Rules
from game.renderer import Renderer
from game.ui import Button, Slider, TextInput, UIManager
from game.patterns import PatternManager

pygame.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
GRID_WIDTH = 60
GRID_HEIGHT = 50
CELL_SIZE = 10

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Game of Life")

font = pygame.font.Font(None, 24)
small_font = pygame.font.Font(None, 18)

grid = Grid(GRID_WIDTH, GRID_HEIGHT)
grid.randomize(0.2)

renderer = Renderer(screen, grid, CELL_SIZE)

ui = UIManager(10, 10)

def toggle_play():
    global playing
    playing = not playing

playing = False

btn_play = ui.add(Button(10, 10, 80, 30, "Play", toggle_play))
btn_step = ui.add(Button(100, 10, 80, 30, "Step", lambda: grid.step()))
btn_clear = ui.add(Button(10, 50, 80, 30, "Clear", grid.clear))
btn_random = ui.add(Button(100, 50, 80, 30, "Random", lambda: grid.randomize(0.2)))

speed_slider = ui.add(Slider(10, 100, 170, 20, 1, 60, 10, "Speed"))

rule_input = ui.add(TextInput(10, 150, 170, 30, "Rule (B3/S23)", "B3/S23"))

def save_pattern():
    pm = PatternManager()
    pm.save_pattern("pattern", grid)

def load_pattern():
    pm = PatternManager()
    patterns = pm.list_patterns()
    if patterns:
        data = pm.load_pattern(patterns[0])
        grid.width, grid.height = data["grid_size"]
        grid.cells = np.zeros((grid.height, grid.width), dtype=np.int8)
        for x, y in data["cells"]:
            grid.set_cell(x, y, 1)
        if "rules" in data:
            grid.rules = Rules(
                birth=set(map(str, data["rules"]["birth"])),
                survival=set(map(str, data["rules"]["survival"]))
            )
        renderer.grid = grid

btn_save = ui.add(Button(10, 200, 80, 30, "Save", save_pattern))
btn_load = ui.add(Button(100, 200, 80, 30, "Load", load_pattern))

clock = pygame.time.Clock()
last_update = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if mx > renderer.grid_x and my > renderer.grid_y:
                gx, gy = renderer.grid_to_screen(mx, my)
                if 0 <= gx < grid.width and 0 <= gy < grid.height:
                    if event.button == 1:
                        grid.toggle_cell(gx, gy)
                    elif event.button == 3:
                        grid.set_cell(gx, gy, 0)
        
        if event.type == pygame.MOUSEMOTION and event.buttons[0]:
            mx, my = event.pos
            if mx > renderer.grid_x and my > renderer.grid_y:
                gx, gy = renderer.grid_to_screen(mx, my)
                if 0 <= gx < grid.width and 0 <= gy < grid.height:
                    grid.set_cell(gx, gy, 1)
        
        ui.handle_event(event)
    
    if playing:
        current_time = pygame.time.get_ticks()
        speed = int(speed_slider.value)
        if current_time - last_update > 1000 // speed:
            grid.step()
            last_update = current_time
    
    screen.fill((20, 20, 30))
    pygame.draw.rect(screen, (50, 50, 60), (0, 0, 200, SCREEN_HEIGHT))
    
    renderer.render()
    ui.draw(screen, font)
    
    gen_text = font.render(f"Generation: {grid.generation}", True, (200, 200, 200))
    screen.blit(gen_text, (10, 250))
    
    rule_text = rule_input.text
    try:
        grid.rules = Rules.from_string(rule_text)
    except:
        pass
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
```

---

### Task 8: Test & Verify

**Step 1: Run the application**

Run: `python main.py`

Expected: Window opens with Game of Life grid, buttons work, play/pause works, speed slider works, cells can be clicked to toggle

---

### Task 9: Create Sample Pattern

**Files:**
- Create: `patterns/glider.json`

```json
{
  "name": "Glider",
  "version": "1.0",
  "rules": {"birth": [3], "survival": [2, 3]},
  "grid_size": [20, 20],
  "cells": [[1, 0], [2, 1], [0, 2], [1, 2], [2, 2]]
}
```

---

## Plan complete

**Saved to:** `docs/plans/2026-02-22-gameoflife-implementation.md`

**Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

Which approach?

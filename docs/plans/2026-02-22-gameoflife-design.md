# Game of Life - Design Document

## Overview

A Python + Pygame implementation of Conway's Game of Life with customizable rules, interactive editing, and pattern save/load functionality.

## Architecture

```
gameoflife/
├── main.py          # Entry point, main game loop
├── game.py          # Game logic (grid, rules, step simulation)
├── renderer.py      # Pygame rendering (grid, cells, colors)
├── ui.py            # UI controls (buttons, sliders)
├── patterns.py      # Save/load patterns to JSON files
└── patterns/        # Directory for saved patterns
    └── *.json
```

## Features

### Core Features
- Play/pause simulation
- Step forward one generation
- Clear grid
- Randomize grid

### Controls
- Speed slider (1-60 FPS)
- Grid size adjustment
- Customizable rules via text input
- Preset rules dropdown

### Interactive Editing
- Left click to toggle cells
- Click + drag to draw
- Right click to erase
- Optional scroll wheel zoom

### Pattern Management
- Save patterns to JSON
- Load patterns from files
- Patterns include rule settings

## Customizable Rules

The `Rules` class supports any Life-like cellular automaton:

```python
class Rules:
    birth: set[int]       # Neighbor counts for birth
    survival: set[int]    # Neighbor counts for survival
```

**Popular presets:**
- B3/S23 - Conway's Life (default)
- B36/S23 - HighLife
- B3678/S34678 - Day & Night
- B1/S1 - Gnarl

## Pattern File Format

```json
{
  "name": "Pattern Name",
  "version": "1.0",
  "rules": {"birth": [3], "survival": [2, 3]},
  "grid_size": [50, 50],
  "cells": [[x1, y1], [x2, y2], ...]
}
```

## Technical Details

- Grid stored as 2D numpy array for performance
- Pygame for rendering and input handling
- UI controls on left side panel
- Generation counter display
- Visual feedback: bright cells (alive), dark background (dead)

## Dependencies

- pygame
- numpy

## Game Loop

1. Initialize grid, UI, renderer
2. While running:
   - Handle events (mouse clicks, button presses)
   - If playing: update grid based on rules
   - Render grid + UI
   - Tick at specified FPS

# Bug Fixes + Web UI Design

## Overview

Fix identified bugs and add Web UI using FastAPI + WebSocket for remote control.

## Part 1: Bug Fixes

### 1. Numba JIT Fix
**File:** `game/algorithms/numba_jit.py`

**Problem:** Numba's `@njit` cannot handle Python `set` membership efficiently.

**Fix:** Convert sets to tuples before passing to JIT function.

### 2. Exception Handling
**File:** `main.py`

**Problem:** Bare `except:` silently swallows all errors.

**Fix:** Use specific exception handling `except Exception as e:`.

### 3. Circular Import Prevention
**File:** `game/grid.py`

**Problem:** Import inside `__init__` could cause circular import issues.

**Fix:** Use lazy import with caching.

## Part 2: Web UI Architecture

```
gameoflife/
├── server.py              # FastAPI + WebSocket server (~150 lines)
├── static/
│   ├── index.html         # Frontend UI (~150 lines)
│   ├── style.css          # Styling (~100 lines)
│   └── app.js             # WebSocket + Canvas (~200 lines)
├── game/
│   ├── grid.py            # Add to_dict() / from_dict()
│   └── ...
```

## Communication Flow

```
Browser <--WebSocket--> FastAPI server --> Grid/Algorithms
         (JSON state)    (game logic)
```

## API Design

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve HTML |
| `/ws` | WebSocket | Real-time grid updates |
| `/api/grid/cell` | POST | Toggle cell |
| `/api/grid/clear` | POST | Clear grid |
| `/api/grid/randomize` | POST | Randomize grid |
| `/api/grid/size` | POST | Resize grid |
| `/api/algorithm` | POST | Switch algorithm |
| `/api/rule` | POST | Update rules |
| `/api/patterns` | GET/POST | List/Save patterns |

## WebSocket Message Format

```json
{
  "type": "state",
  "grid": [[0, 1, ...], ...],
  "generation": 10,
  "algorithm": "NumPy Vectorized",
  "time_ms": 2.5
}
```

## Features

- All desktop features available in web
- Real-time grid updates via WebSocket
- Canvas-based rendering
- Algorithm comparison panel
- Visualization area

## Dependencies

- fastapi
- uvicorn[standard]
- websockets

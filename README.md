# Game of Life

Conway's Game of Life implementation with multiple algorithms and epidemic simulation mode.

## Features

### Game of Life
- 5 algorithm implementations with real-time speed comparison
- Customizable rules (B/S notation)
- Adjustable grid size (up to 500x500)
- Pattern save/load
- Web UI with WebSocket real-time updates

### Algorithms
1. **Python Loop** - Basic double for-loop implementation
2. **NumPy Vectorized** - NumPy array operations
3. **SciPy Convolution** - Using scipy.ndimage.convolve
4. **Sparse Matrix** - Scipy sparse matrix multiplication
5. **Numba JIT** - Just-in-time compiled version (fastest)

### Epidemic Simulation (SEIR Model)
- S(susceptible) → E(exposed) → I(infected) → R(recovered)
- Control strategies: vaccination, testing, social distancing
- Real-time SEIR curve visualization
- R0 calculation

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Web UI (Recommended)

```bash
uvicorn server:app --reload
```

Open http://localhost:8000 for Game of Life
Open http://localhost:8000/epidemic for Epidemic Simulation

### Desktop (Pygame)

```bash
python main.py
```

## Project Structure

```
gameoflife/
├── main.py              # Desktop Pygame application
├── server.py            # FastAPI + WebSocket server
├── requirements.txt     # Dependencies
├── game/
│   ├── grid.py          # Grid class with algorithm integration
│   ├── rules.py         # Rules class (B/S notation)
│   ├── algorithms/      # 5 algorithm implementations
│   ├── epidemic/        # SEIR epidemic simulation
│   ├── renderer.py      # Pygame renderer
│   └── ui.py            # UI components
├── static/
│   ├── index.html       # Game of Life web UI
│   ├── app.js           # Game of Life frontend
│   ├── epidemic.html    # Epidemic web UI
│   ├── epidemic.js      # Epidemic frontend
│   └── style.css        # Styles
├── patterns/            # Saved patterns
├── tests/               # pytest tests
└── docs/plans/          # Design documents
```

## Controls

### Game of Life
- **Click** - Toggle cell
- **Drag** - Draw cells
- **Play/Pause** - Start/stop simulation
- **Step** - Advance one generation
- **Clear** - Clear grid
- **Random** - Randomize grid

### Epidemic Simulation
- **Click** - Infect cell
- **Vaccinate** - Apply vaccination strategy
- **Test** - Apply testing strategy
- **Social Distance** - Adjust neighbor contact limit

## Rules Format

Uses B/S (Birth/Survival) notation:
- `B3/S23` - Classic Conway's Game of Life (default)
- `B36/S23` - HighLife
- `B3678/S34678` - Day & Night

## License

MIT

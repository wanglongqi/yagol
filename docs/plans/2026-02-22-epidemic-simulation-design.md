# Epidemic Simulation Mode Design

## Overview

Add a new simulation mode for epidemic spreading using SEIR model with control strategies visualization.

## SEIR Model

**States:**
| State | Color | Description |
|-------|-------|-------------|
| S (Susceptible) | Blue | Can be infected |
| E (Exposed) | Yellow | Infected but not contagious (incubation) |
| I (Infected) | Red | Contagious |
| R (Recovered) | Green | Immune |

**Transitions:**
- S → E: `infection_rate × infected_neighbors`
- E → I: After `incubation_days`
- I → R: After `recovery_days`

## Parameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| infection_rate | 0.3 | 0-1 | Probability per infected neighbor |
| incubation_days | 5 | 1-14 | Days before becoming contagious |
| recovery_days | 10 | 1-30 | Days to recover |
| initial_infected | 5 | 1-100 | Starting infected count |

## Control Strategies

### 1. Social Distancing
- Reduces effective neighbors (0-8)
- UI: Slider control

### 2. Vaccination
- Converts random S → R
- UI: Button + coverage percentage slider

### 3. Testing + Isolation
- Periodically detects and isolates I cells
- UI: Button + testing frequency slider

### 4. Lockdown Zone
- Draw rectangle to create lockdown zone
- Movement restricted within zone
- UI: Click-drag to define zone

## Architecture

```
gameoflife/
├── game/
│   ├── epidemic/
│   │   ├── __init__.py
│   │   ├── models.py       # SEIR state machine
│   │   ├── strategies.py   # Control strategies
│   │   └── simulation.py   # Simulation engine
├── server.py               # Add epidemic endpoints
├── static/
│   ├── epidemic.html       # Epidemic UI
│   ├── epidemic.js         # Simulation control
│   └── chart.min.js        # For curve plotting
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/epidemic` | GET | Serve epidemic page |
| `/api/epidemic/start` | POST | Start simulation |
| `/api/epidemic/step` | POST | Advance one step |
| `/api/epidemic/reset` | POST | Reset simulation |
| `/api/epidemic/params` | POST | Set parameters |
| `/api/epidemic/vaccinate` | POST | Apply vaccination |
| `/api/epidemic/test` | POST | Apply testing |
| `/ws/epidemic` | WebSocket | Real-time updates |

## WebSocket Message Format

```json
{
  "type": "state",
  "grid": [[0, 1, 2, ...], ...],
  "stats": {
    "susceptible": 800,
    "exposed": 50,
    "infected": 100,
    "recovered": 50
  },
  "day": 15,
  "r0": 2.5
}
```

## Visualization

1. **Grid Display**: Color-coded states
2. **Curve Chart**: S/E/I/R over time (using Chart.js)
3. **Stats Panel**: Current counts, R0, peak day

## Files to Create/Modify

| File | Action | Lines |
|------|--------|-------|
| `game/epidemic/__init__.py` | Create | ~10 |
| `game/epidemic/models.py` | Create | ~80 |
| `game/epidemic/simulation.py` | Create | ~120 |
| `game/epidemic/strategies.py` | Create | ~60 |
| `server.py` | Modify | +50 |
| `static/epidemic.html` | Create | ~100 |
| `static/epidemic.js` | Create | ~150 |
| `static/style.css` | Modify | +30 |

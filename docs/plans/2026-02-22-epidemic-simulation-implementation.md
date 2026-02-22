# Epidemic Simulation Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal:** Add SEIR epidemic simulation mode with control strategies and visualization.

**Architecture:** Create `game/epidemic/` module with SEIR model, strategies, and simulation engine. Extend server.py with epidemic endpoints and WebSocket. Create epidemic.html/js frontend with Chart.js for curve plotting.

**Tech Stack:** Python, FastAPI, WebSocket, Chart.js, Canvas

---

### Task 1: Create Epidemic Module Structure

**Files:**
- Create: `game/epidemic/__init__.py`

**Step 1: Create the module directory and init file**

```python
from game.epidemic.models import SEIRState, SEIRGrid
from game.epidemic.simulation import EpidemicSimulation
from game.epidemic.strategies import VaccinationStrategy, TestingStrategy, SocialDistancing, LockdownZone

__all__ = [
    'SEIRState', 'SEIRGrid', 'EpidemicSimulation',
    'VaccinationStrategy', 'TestingStrategy', 'SocialDistancing', 'LockdownZone'
]
```

**Verify:** Run `python -c "from game.epidemic import SEIRState; print('OK')"` (will fail until next task)

---

### Task 2: SEIR Models

**Files:**
- Create: `game/epidemic/models.py`
- Create: `tests/test_epidemic_models.py`

**Step 1: Write the test**

```python
import pytest
import numpy as np
from game.epidemic.models import SEIRState, SEIRGrid

def test_seir_state_enum():
    assert SEIRState.SUSCEPTIBLE.value == 0
    assert SEIRState.EXPOSED.value == 1
    assert SEIRState.INFECTED.value == 2
    assert SEIRState.RECOVERED.value == 3

def test_seir_grid_create():
    grid = SEIRGrid(10, 10)
    assert grid.width == 10
    assert grid.height == 10
    assert grid.cells.shape == (10, 10)
    assert np.all(grid.cells == SEIRState.SUSCEPTIBLE.value)

def test_seir_grid_infect():
    grid = SEIRGrid(10, 10)
    grid.infect(5, 5)
    assert grid.cells[5, 5] == SEIRState.INFECTED.value

def test_seir_grid_count():
    grid = SEIRGrid(10, 10)
    grid.infect(0, 0)
    grid.infect(1, 1)
    counts = grid.count_states()
    assert counts[SEIRState.INFECTED] == 2
    assert counts[SEIRState.SUSCEPTIBLE] == 98
```

**Step 2: Run test (will fail)**

Run: `PYTHONPATH=. pytest tests/test_epidemic_models.py -v`

**Step 3: Implement models.py**

```python
import numpy as np
from enum import IntEnum
from dataclasses import dataclass
from typing import Dict, Tuple

class SEIRState(IntEnum):
    SUSCEPTIBLE = 0
    EXPOSED = 1
    INFECTED = 2
    RECOVERED = 3

@dataclass
class SEIRParams:
    infection_rate: float = 0.3
    incubation_days: int = 5
    recovery_days: int = 10
    initial_infected: int = 5

class SEIRGrid:
    def __init__(self, width: int, height: int, params: SEIRParams = None):
        self.width = width
        self.height = height
        self.params = params or SEIRParams()
        self.cells = np.zeros((height, width), dtype=np.int8)
        self.days_infected = np.zeros((height, width), dtype=np.int16)
        self.days_exposed = np.zeros((height, width), dtype=np.int16)
        self.day = 0
    
    def infect(self, x: int, y: int):
        self.cells[y, x] = SEIRState.INFECTED.value
        self.days_infected[y, x] = 0
    
    def expose(self, x: int, y: int):
        self.cells[y, x] = SEIRState.EXPOSED.value
        self.days_exposed[y, x] = 0
    
    def count_states(self) -> Dict[SEIRState, int]:
        counts = {}
        for state in SEIRState:
            counts[state] = int(np.sum(self.cells == state.value))
        return counts
    
    def count_infected_neighbors(self, x: int, y: int) -> int:
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = (x + dx) % self.width, (y + dy) % self.height
                if self.cells[ny, nx] == SEIRState.INFECTED.value:
                    count += 1
        return count
    
    def to_dict(self) -> dict:
        counts = self.count_states()
        return {
            "width": self.width,
            "height": self.height,
            "cells": self.cells.tolist(),
            "day": self.day,
            "stats": {
                "susceptible": counts[SEIRState.SUSCEPTIBLE],
                "exposed": counts[SEIRState.EXPOSED],
                "infected": counts[SEIRState.INFECTED],
                "recovered": counts[SEIRState.RECOVERED],
            }
        }
```

**Step 4: Run tests**

Run: `PYTHONPATH=. pytest tests/test_epidemic_models.py -v`

---

### Task 3: Epidemic Simulation Engine

**Files:**
- Create: `game/epidemic/simulation.py`
- Create: `tests/test_epidemic_simulation.py`

**Step 1: Write the test**

```python
import pytest
import numpy as np
from game.epidemic.models import SEIRGrid, SEIRParams
from game.epidemic.simulation import EpidemicSimulation

def test_simulation_create():
    sim = EpidemicSimulation(20, 20)
    assert sim.grid.width == 20
    
def test_simulation_step():
    sim = EpidemicSimulation(20, 20, initial_infected=5)
    sim.step()
    assert sim.grid.day == 1

def test_simulation_spread():
    np.random.seed(42)
    params = SEIRParams(infection_rate=1.0, incubation_days=1, recovery_days=100)
    sim = EpidemicSimulation(10, 10, params=params, initial_infected=1)
    sim.grid.infect(5, 5)
    initial_i = sim.grid.count_states()[SEIRState.INFECTED]
    for _ in range(5):
        sim.step()
    final_i = sim.grid.count_states()[SEIRState.INFECTED]
    assert final_i >= initial_i
```

**Step 2: Run test (will fail)**

**Step 3: Implement simulation.py**

```python
import numpy as np
from game.epidemic.models import SEIRGrid, SEIRParams, SEIRState
from typing import Optional

class EpidemicSimulation:
    def __init__(self, width: int, height: int, params: SEIRParams = None, initial_infected: int = 5):
        self.grid = SEIRGrid(width, height, params)
        self.initial_infected = initial_infected
        self.social_distance_neighbors = 8
        self.history = []
        self._init_infected()
    
    def _init_infected(self):
        positions = np.random.choice(
            self.grid.width * self.grid.height,
            size=min(self.initial_infected, self.grid.width * self.grid.height),
            replace=False
        )
        for pos in positions:
            x, y = pos % self.grid.width, pos // self.grid.width
            self.grid.infect(x, y)
    
    def step(self):
        new_cells = self.grid.cells.copy()
        h, w = self.grid.height, self.grid.width
        
        for y in range(h):
            for x in range(w):
                state = self.grid.cells[y, x]
                
                if state == SEIRState.SUSCEPTIBLE.value:
                    neighbors = self.grid.count_infected_neighbors(x, y)
                    effective_neighbors = min(neighbors, self.social_distance_neighbors)
                    if effective_neighbors > 0:
                        prob = 1 - (1 - self.grid.params.infection_rate) ** effective_neighbors
                        if np.random.random() < prob:
                            new_cells[y, x] = SEIRState.EXPOSED.value
                            self.grid.days_exposed[y, x] = 0
                
                elif state == SEIRState.EXPOSED.value:
                    self.grid.days_exposed[y, x] += 1
                    if self.grid.days_exposed[y, x] >= self.grid.params.incubation_days:
                        new_cells[y, x] = SEIRState.INFECTED.value
                        self.grid.days_infected[y, x] = 0
                
                elif state == SEIRState.INFECTED.value:
                    self.grid.days_infected[y, x] += 1
                    if self.grid.days_infected[y, x] >= self.grid.params.recovery_days:
                        new_cells[y, x] = SEIRState.RECOVERED.value
        
        self.grid.cells = new_cells
        self.grid.day += 1
        self.history.append(self.grid.count_states())
    
    def reset(self):
        self.grid = SEIRGrid(self.grid.width, self.grid.height, self.grid.params)
        self.history = []
        self._init_infected()
    
    def get_r0(self) -> float:
        if len(self.history) < 2:
            return 0.0
        prev = self.history[-2] if len(self.history) >= 2 else self.history[-1]
        curr = self.history[-1]
        new_exposed = curr[SEIRState.EXPOSED] - prev[SEIRState.EXPOSED]
        new_recovered = curr[SEIRState.RECOVERED] - prev[SEIRState.RECOVERED]
        if new_recovered > 0:
            return new_exposed / new_recovered
        return 0.0
```

**Step 4: Run tests**

---

### Task 4: Control Strategies

**Files:**
- Create: `game/epidemic/strategies.py`

**Step 1: Implement strategies**

```python
import numpy as np
from game.epidemic.models import SEIRGrid, SEIRState
from typing import List, Tuple

class SocialDistancing:
    def __init__(self, max_neighbors: int = 8):
        self.max_neighbors = max_neighbors
    
    def apply(self, simulation):
        simulation.social_distance_neighbors = self.max_neighbors

class VaccinationStrategy:
    def __init__(self, coverage: float = 0.5):
        self.coverage = coverage
    
    def apply(self, simulation):
        grid = simulation.grid
        susceptible = []
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.cells[y, x] == SEIRState.SUSCEPTIBLE.value:
                    susceptible.append((x, y))
        
        n_vaccinate = int(len(susceptible) * self.coverage)
        to_vaccinate = np.random.choice(len(susceptible), size=n_vaccinate, replace=False)
        
        for idx in to_vaccinate:
            x, y = susceptible[idx]
            grid.cells[y, x] = SEIRState.RECOVERED.value

class TestingStrategy:
    def __init__(self, detection_rate: float = 0.5):
        self.detection_rate = detection_rate
    
    def apply(self, simulation):
        grid = simulation.grid
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.cells[y, x] == SEIRState.INFECTED.value:
                    if np.random.random() < self.detection_rate:
                        grid.cells[y, x] = SEIRState.RECOVERED.value

class LockdownZone:
    def __init__(self, x1: int, y1: int, x2: int, y2: int):
        self.x1, self.y1 = min(x1, x2), min(y1, y2)
        self.x2, self.y2 = max(x1, x2), max(y1, y2)
    
    def is_in_zone(self, x: int, y: int) -> bool:
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2
    
    def apply(self, simulation):
        pass
```

---

### Task 5: Server Endpoints

**Files:**
- Modify: `server.py`

**Add to server.py:**

```python
from game.epidemic import EpidemicSimulation, SEIRParams
from game.epidemic.strategies import VaccinationStrategy, TestingStrategy, SocialDistancing

epidemic_sim = None

@app.get("/epidemic")
async def epidemic_page():
    return FileResponse("static/epidemic.html")

@app.post("/api/epidemic/start")
async def start_epidemic(
    width: int = 60, height: int = 50,
    infection_rate: float = 0.3,
    incubation_days: int = 5,
    recovery_days: int = 10,
    initial_infected: int = 5
):
    global epidemic_sim
    params = SEIRParams(infection_rate, incubation_days, recovery_days, initial_infected)
    epidemic_sim = EpidemicSimulation(width, height, params, initial_infected)
    return epidemic_sim.grid.to_dict()

@app.post("/api/epidemic/step")
async def step_epidemic():
    global epidemic_sim
    if epidemic_sim:
        epidemic_sim.step()
        return epidemic_sim.grid.to_dict()
    return {"error": "No simulation"}

@app.post("/api/epidemic/reset")
async def reset_epidemic():
    global epidemic_sim
    if epidemic_sim:
        epidemic_sim.reset()
        return epidemic_sim.grid.to_dict()
    return {"error": "No simulation"}

@app.post("/api/epidemic/vaccinate")
async def vaccinate(coverage: float = 0.3):
    global epidemic_sim
    if epidemic_sim:
        VaccinationStrategy(coverage).apply(epidemic_sim)
        return epidemic_sim.grid.to_dict()
    return {"error": "No simulation"}

@app.post("/api/epidemic/test")
async def test_population(detection_rate: float = 0.5):
    global epidemic_sim
    if epidemic_sim:
        TestingStrategy(detection_rate).apply(epidemic_sim)
        return epidemic_sim.grid.to_dict()
    return {"error": "No simulation"}

@app.post("/api/epidemic/social_distance")
async def set_social_distance(max_neighbors: int = 4):
    global epidemic_sim
    if epidemic_sim:
        SocialDistancing(max_neighbors).apply(epidemic_sim)
        return {"max_neighbors": max_neighbors}
    return {"error": "No simulation"}

@app.get("/api/epidemic/history")
async def get_history():
    global epidemic_sim
    if epidemic_sim:
        return {"history": [{k.name: v for k, v in h.items()} for h in epidemic_sim.history]}
    return {"error": "No simulation"}
```

---

### Task 6: Epidemic Frontend HTML

**Files:**
- Create: `static/epidemic.html`

```html
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Epidemic Simulation</title>
    <link rel="stylesheet" href="/static/style.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div class="container">
        <aside class="sidebar">
            <h2>Epidemic Simulation</h2>
            <p class="model-info">SEIR Model</p>
            
            <div class="control-group">
                <h3>Parameters</h3>
                <label>Infection Rate: <span id="infectionRateValue">0.3</span></label>
                <input type="range" id="infectionRate" min="0" max="1" step="0.05" value="0.3">
                
                <label>Incubation Days: <span id="incubationValue">5</span></label>
                <input type="range" id="incubationDays" min="1" max="14" value="5">
                
                <label>Recovery Days: <span id="recoveryValue">10</span></label>
                <input type="range" id="recoveryDays" min="1" max="30" value="10">
            </div>
            
            <div class="controls">
                <button id="startBtn">Start</button>
                <button id="playBtn">Play</button>
                <button id="stepBtn">Step</button>
                <button id="resetBtn">Reset</button>
            </div>
            
            <div class="control-group">
                <h3>Control Strategies</h3>
                <label>Social Distance (neighbors): <span id="socialDistValue">8</span></label>
                <input type="range" id="socialDistance" min="1" max="8" value="8">
                
                <label>Vaccination Coverage: <span id="vaccValue">30</span>%</label>
                <input type="range" id="vaccination" min="0" max="100" value="30">
                <button id="vaccinateBtn">Vaccinate</button>
                
                <label>Detection Rate: <span id="testValue">50</span>%</label>
                <input type="range" id="testing" min="0" max="100" value="50">
                <button id="testBtn">Test & Isolate</button>
            </div>
            
            <div class="stats epidemic-stats">
                <p>Day: <span id="day">0</span></p>
                <p>Susceptible: <span id="susceptible">0</span></p>
                <p>Exposed: <span id="exposed">0</span></p>
                <p>Infected: <span id="infected">0</span></p>
                <p>Recovered: <span id="recovered">0</span></p>
                <p>R0: <span id="r0">0.00</span></p>
            </div>
        </aside>
        
        <main class="main-content epidemic-main">
            <canvas id="gridCanvas"></canvas>
            <div class="chart-container">
                <canvas id="seirChart"></canvas>
            </div>
        </main>
    </div>
    
    <script src="/static/epidemic.js"></script>
</body>
</html>
```

---

### Task 7: Epidemic Frontend JavaScript

**Files:**
- Create: `static/epidemic.js`

```javascript
const canvas = document.getElementById('gridCanvas');
const ctx = canvas.getContext('2d');
const chartCanvas = document.getElementById('seirChart');

const CELL_SIZE = 10;
const COLORS = {
    0: '#3498db',  // Susceptible - Blue
    1: '#f1c40f',  // Exposed - Yellow
    2: '#e74c3c',  // Infected - Red
    3: '#2ecc71'   // Recovered - Green
};

let simulation = null;
let playing = false;
let playInterval = null;
let chart = null;
let historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };

function initChart() {
    chart = new Chart(chartCanvas, {
        type: 'line',
        data: {
            labels: historyData.days,
            datasets: [
                { label: 'Susceptible', data: historyData.susceptible, borderColor: '#3498db', fill: false },
                { label: 'Exposed', data: historyData.exposed, borderColor: '#f1c40f', fill: false },
                { label: 'Infected', data: historyData.infected, borderColor: '#e74c3c', fill: false },
                { label: 'Recovered', data: historyData.recovered, borderColor: '#2ecc71', fill: false }
            ]
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true } }
        }
    });
}

function render() {
    if (!simulation) return;
    
    const width = simulation.width * CELL_SIZE;
    const height = simulation.height * CELL_SIZE;
    
    canvas.width = width;
    canvas.height = height;
    
    for (let y = 0; y < simulation.height; y++) {
        for (let x = 0; x < simulation.width; x++) {
            ctx.fillStyle = COLORS[simulation.cells[y][x]];
            ctx.fillRect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
        }
    }
}

function updateStats(data) {
    document.getElementById('day').textContent = data.day;
    document.getElementById('susceptible').textContent = data.stats.susceptible;
    document.getElementById('exposed').textContent = data.stats.exposed;
    document.getElementById('infected').textContent = data.stats.infected;
    document.getElementById('recovered').textContent = data.stats.recovered;
    
    historyData.days.push(data.day);
    historyData.susceptible.push(data.stats.susceptible);
    historyData.exposed.push(data.stats.exposed);
    historyData.infected.push(data.stats.infected);
    historyData.recovered.push(data.stats.recovered);
    
    if (chart) chart.update();
}

async function startSimulation() {
    const infectionRate = document.getElementById('infectionRate').value;
    const incubationDays = document.getElementById('incubationDays').value;
    const recoveryDays = document.getElementById('recoveryDays').value;
    
    const response = await fetch(`/api/epidemic/start?infection_rate=${infectionRate}&incubation_days=${incubationDays}&recovery_days=${recoveryDays}`);
    simulation = await response.json();
    historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };
    initChart();
    render();
    updateStats(simulation);
}

async function stepSimulation() {
    const response = await fetch('/api/epidemic/step', { method: 'POST' });
    simulation = await response.json();
    render();
    updateStats(simulation);
}

async function resetSimulation() {
    const response = await fetch('/api/epidemic/reset', { method: 'POST' });
    simulation = await response.json();
    historyData = { susceptible: [], exposed: [], infected: [], recovered: [], days: [] };
    if (chart) chart.destroy();
    initChart();
    render();
    updateStats(simulation);
}

async function vaccinate() {
    const coverage = document.getElementById('vaccination').value / 100;
    const response = await fetch(`/api/epidemic/vaccinate?coverage=${coverage}`, { method: 'POST' });
    simulation = await response.json();
    render();
    updateStats(simulation);
}

async function testPopulation() {
    const rate = document.getElementById('testing').value / 100;
    const response = await fetch(`/api/epidemic/test?detection_rate=${rate}`, { method: 'POST' });
    simulation = await response.json();
    render();
    updateStats(simulation);
}

async function setSocialDistance() {
    const neighbors = document.getElementById('socialDistance').value;
    await fetch(`/api/epidemic/social_distance?max_neighbors=${neighbors}`, { method: 'POST' });
    document.getElementById('socialDistValue').textContent = neighbors;
}

document.getElementById('startBtn').addEventListener('click', startSimulation);
document.getElementById('stepBtn').addEventListener('click', stepSimulation);
document.getElementById('resetBtn').addEventListener('click', resetSimulation);
document.getElementById('vaccinateBtn').addEventListener('click', vaccinate);
document.getElementById('testBtn').addEventListener('click', testPopulation);

document.getElementById('socialDistance').addEventListener('input', (e) => {
    document.getElementById('socialDistValue').textContent = e.target.value;
    setSocialDistance();
});

document.getElementById('infectionRate').addEventListener('input', (e) => {
    document.getElementById('infectionRateValue').textContent = e.target.value;
});
document.getElementById('incubationDays').addEventListener('input', (e) => {
    document.getElementById('incubationValue').textContent = e.target.value;
});
document.getElementById('recoveryDays').addEventListener('input', (e) => {
    document.getElementById('recoveryValue').textContent = e.target.value;
});
document.getElementById('vaccination').addEventListener('input', (e) => {
    document.getElementById('vaccValue').textContent = e.target.value;
});
document.getElementById('testing').addEventListener('input', (e) => {
    document.getElementById('testValue').textContent = e.target.value;
});

document.getElementById('playBtn').addEventListener('click', () => {
    playing = !playing;
    document.getElementById('playBtn').textContent = playing ? 'Pause' : 'Play';
    if (playing) {
        playInterval = setInterval(stepSimulation, 100);
    } else {
        clearInterval(playInterval);
    }
});

startSimulation();
```

---

### Task 8: Update Style CSS

**Files:**
- Modify: `static/style.css`

Add epidemic-specific styles:

```css
.model-info {
    color: #888;
    font-size: 0.85rem;
    margin-bottom: 15px;
}

.epidemic-stats p {
    display: flex;
    justify-content: space-between;
}

.epidemic-main {
    gap: 20px;
}

.chart-container {
    background: #16213e;
    padding: 15px;
    border-radius: 8px;
    max-height: 300px;
}

.control-group h3 {
    color: #00d9ff;
    font-size: 0.9rem;
    margin-bottom: 10px;
}
```

---

### Task 9: Tests and Verification

**Step 1: Run all tests**

Run: `PYTHONPATH=. pytest tests/ -v`

**Step 2: Test epidemic endpoint**

Run: `curl -X POST "http://localhost:8000/api/epidemic/start?width=20&height=20"`

**Step 3: Manual test**

Start server: `uvicorn server:app --reload`
Open: `http://localhost:8000/epidemic`

---

### Task 10: Commit

```bash
git add .
git commit -m "feat: Add epidemic simulation mode

- SEIR model (Susceptible, Exposed, Infected, Recovered)
- Control strategies: vaccination, testing, social distancing
- Real-time visualization with Chart.js curve
- Web UI with parameter controls"
```

---

## Plan Complete

**Saved to:** `docs/plans/2026-02-22-epidemic-simulation-implementation.md`

**Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

Which approach?

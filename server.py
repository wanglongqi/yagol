import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from game.grid import Grid
from game.rules import Rules
from game.algorithms import (
    LoopAlgorithm, NumpyVectorizedAlgorithm,
    ScipyConvolutionAlgorithm, SparseAlgorithm,
    NumbaJITAlgorithm
)
from game.epidemic import EpidemicSimulation, SEIRParams
from game.epidemic.strategies import VaccinationStrategy, TestingStrategy, SocialDistancing

app = FastAPI(title="Game of Life")

ALGORITHMS = {
    "Python Loop": LoopAlgorithm,
    "NumPy Vectorized": NumpyVectorizedAlgorithm,
    "SciPy Convolution": ScipyConvolutionAlgorithm,
    "Sparse Matrix": SparseAlgorithm,
    "Numba JIT": NumbaJITAlgorithm,
}

grid = Grid(120, 50)
grid.randomize(0.2)
playing = False
speed = 10
clients = []


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/api/state")
async def get_state():
    return grid.to_dict()


@app.post("/api/play")
async def toggle_play():
    global playing
    playing = not playing
    return {"playing": playing}


@app.post("/api/step")
async def step():
    grid.step()
    return grid.to_dict()


@app.post("/api/clear")
async def clear():
    global playing
    playing = False
    grid.clear()
    return grid.to_dict()


@app.post("/api/randomize")
async def randomize(density: float = 0.2):
    global playing
    playing = False
    grid.randomize(density)
    return grid.to_dict()


@app.post("/api/grid/size")
async def set_size(width: int, height: int):
    global grid
    grid.width = min(width, 800)
    grid.height = min(height, 500)
    grid.cells = grid.cells[:grid.height, :grid.width] if grid.cells.shape[0] >= grid.height and grid.cells.shape[1] >= grid.width else __import__('numpy').zeros((grid.height, grid.width), dtype=__import__('numpy').int8)
    return grid.to_dict()


@app.post("/api/cell/toggle")
async def toggle_cell(x: int, y: int):
    grid.toggle_cell(x, y)
    return grid.to_dict()


@app.post("/api/algorithm")
async def set_algorithm(name: str):
    if name in ALGORITHMS:
        grid.algorithm = ALGORITHMS[name]()
    return {"algorithm": grid.algorithm.name}


@app.post("/api/rules")
async def set_rules(rule_str: str):
    try:
        grid.rules = Rules.from_string(rule_str)
        return {"rules": grid.rules.to_string()}
    except ValueError as e:
        return {"error": str(e)}


@app.get("/api/algorithms")
async def get_algorithms():
    return list(ALGORITHMS.keys())


@app.get("/api/visualization")
async def get_visualization():
    return grid.algorithm.get_visualization()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    global playing, speed
    await websocket.accept()
    clients.append(websocket)
    
    loop_task = None
    
    try:
        await websocket.send_json(grid.to_dict())
        
        async def game_loop():
            last_update = 0
            while True:
                if playing:
                    import time
                    current = time.time() * 1000
                    interval = 1000 / speed
                    if current - last_update >= interval:
                        time_ms = grid.step_timed()
                        state = grid.to_dict()
                        state["time_ms"] = time_ms
                        await websocket.send_json(state)
                        last_update = current
                await asyncio.sleep(0.016)
        
        loop_task = asyncio.create_task(game_loop())
        
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            
            if msg["type"] == "toggle_play":
                playing = not playing
            elif msg["type"] == "step":
                time_ms = grid.step_timed()
                state = grid.to_dict()
                state["time_ms"] = time_ms
                await websocket.send_json(state)
            elif msg["type"] == "clear":
                playing = False
                grid.clear()
                await websocket.send_json(grid.to_dict())
            elif msg["type"] == "randomize":
                playing = False
                grid.randomize(msg.get("density", 0.2))
                await websocket.send_json(grid.to_dict())
            elif msg["type"] == "toggle_cell":
                grid.toggle_cell(msg["x"], msg["y"])
                await websocket.send_json(grid.to_dict())
            elif msg["type"] == "set_speed":
                speed = msg["speed"]
            elif msg["type"] == "set_algorithm":
                if msg["name"] in ALGORITHMS:
                    grid.algorithm = ALGORITHMS[msg["name"]]()
            elif msg["type"] == "set_rules":
                try:
                    grid.rules = Rules.from_string(msg["rule_str"])
                except:
                    pass
            elif msg["type"] == "set_size":
                w = min(msg.get("width", 120), 500)
                h = min(msg.get("height", 50), 500)
                grid.width = w
                grid.height = h
                import numpy as np
                grid.cells = np.zeros((h, w), dtype=np.int8)
                await websocket.send_json(grid.to_dict())
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        pass
    finally:
        if loop_task:
            loop_task.cancel()
            try:
                await loop_task
            except asyncio.CancelledError:
                pass
        if websocket in clients:
            clients.remove(websocket)


epidemic_sim = None
epidemic_playing = False
epidemic_speed = 5

@app.get("/epidemic")
async def epidemic_page():
    return FileResponse("static/epidemic.html")

@app.post("/api/epidemic/start")
async def start_epidemic(
    width: int = 120, 
    height: int = 50,
    infection_rate: float = 0.3,
    incubation_days: int = 5,
    recovery_days: int = 10,
    initial_infected: int = 5,
    algorithm: str = "numba"
):
    global epidemic_sim, epidemic_playing
    epidemic_playing = False
    params = SEIRParams(infection_rate, incubation_days, recovery_days, initial_infected)
    use_numba = algorithm == "numba"
    epidemic_sim = EpidemicSimulation(width, height, params, initial_infected, use_numba=use_numba)
    return epidemic_sim.grid.to_dict()

@app.post("/api/epidemic/step")
async def step_epidemic():
    global epidemic_sim, epidemic_playing
    if epidemic_sim:
        import time
        start = time.perf_counter()
        epidemic_sim.step()
        step_time_ms = (time.perf_counter() - start) * 1000
        result = epidemic_sim.grid.to_dict()
        result["r0"] = epidemic_sim.get_r0()
        result["step_time_ms"] = step_time_ms
        
        if epidemic_sim.is_ended():
            epidemic_playing = False
            result["ended"] = True
            result["report"] = epidemic_sim.get_report()
        
        return result
    return {"error": "No simulation running"}

@app.post("/api/epidemic/reset")
async def reset_epidemic():
    global epidemic_sim, epidemic_playing
    epidemic_playing = False
    if epidemic_sim:
        epidemic_sim.reset()
        return epidemic_sim.grid.to_dict()
    return {"error": "No simulation running"}

@app.post("/api/epidemic/vaccinate")
async def vaccinate(coverage: float = 0.3):
    global epidemic_sim
    if epidemic_sim:
        VaccinationStrategy(coverage).apply(epidemic_sim)
        return epidemic_sim.grid.to_dict()
    return {"error": "No simulation running"}

@app.post("/api/epidemic/test")
async def test_population(detection_rate: float = 0.5):
    global epidemic_sim
    if epidemic_sim:
        TestingStrategy(detection_rate).apply(epidemic_sim)
        return epidemic_sim.grid.to_dict()
    return {"error": "No simulation running"}

@app.post("/api/epidemic/social_distance")
async def set_social_distance(max_neighbors: int = 4):
    global epidemic_sim
    if epidemic_sim:
        SocialDistancing(max_neighbors).apply(epidemic_sim)
        return {"max_neighbors": max_neighbors}
    return {"error": "No simulation running"}

@app.get("/api/epidemic/history")
async def get_history():
    global epidemic_sim
    if epidemic_sim:
        return {
            "history": [
                {k.name: v for k, v in h.items()} 
                for h in epidemic_sim.history
            ]
        }
    return {"error": "No simulation running"}


app.mount("/static", StaticFiles(directory="static"), name="static")

import pygame
import numpy as np
from game.grid import Grid
from game.rules import Rules
from game.renderer import Renderer
from game.ui import Button, Slider, TextInput, UIManager, Dropdown, SpeedPanel, VisualizationArea, NumberInput
from game.patterns import PatternManager
from game.algorithms import (
    LoopAlgorithm, NumpyVectorizedAlgorithm, 
    ScipyConvolutionAlgorithm, SparseAlgorithm, 
    NumbaJITAlgorithm
)

pygame.init()

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 900

ALGORITHMS = [
    ("Python Loop", LoopAlgorithm),
    ("NumPy Vectorized", NumpyVectorizedAlgorithm),
    ("SciPy Convolution", ScipyConvolutionAlgorithm),
    ("Sparse Matrix", SparseAlgorithm),
    ("Numba JIT", NumbaJITAlgorithm),
]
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

def on_algorithm_change(idx):
    grid.algorithm = ALGORITHMS[idx][1]()

algo_dropdown = ui.add(Dropdown(10, 240, 170, 30, [a[0] for a in ALGORITHMS], on_algorithm_change))

def apply_grid_size():
    global CELL_SIZE
    w = width_input.get_value()
    h = height_input.get_value()
    w = min(w, 80)
    h = min(h, 60)
    grid.width = w
    grid.height = h
    grid.cells = np.zeros((h, w), dtype=np.int8)
    grid.randomize(0.2)
    renderer.grid = grid

width_input = ui.add(NumberInput(10, 290, 60, 25, "Width", 60))
height_input = ui.add(NumberInput(80, 290, 60, 25, "Height", 50))
btn_apply = ui.add(Button(150, 290, 40, 25, "Apply", apply_grid_size))

speed_panel = SpeedPanel(SCREEN_WIDTH - 180, 10)
viz_area = VisualizationArea(renderer.grid_x, renderer.grid_y + grid.height * CELL_SIZE + 20, 
                             grid.width * CELL_SIZE, 150)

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
            time_ms = grid.step_timed()
            speed_panel.set_time(grid.algorithm.name, time_ms)
            viz_area.set_visualization(grid.algorithm.get_visualization())
            last_update = current_time
    
    screen.fill((20, 20, 30))
    pygame.draw.rect(screen, (50, 50, 60), (0, 0, 200, SCREEN_HEIGHT))
    
    renderer.render()
    ui.draw(screen, font)
    
    gen_text = font.render(f"Generation: {grid.generation}", True, (200, 200, 200))
    screen.blit(gen_text, (10, 280))
    
    speed_panel.draw(screen, font)
    viz_area.draw(screen, font, small_font)
    
    rule_text = rule_input.text
    try:
        grid.rules = Rules.from_string(rule_text)
    except (ValueError, AttributeError):
        pass
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()

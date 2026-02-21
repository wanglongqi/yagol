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

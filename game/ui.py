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


class Dropdown:
    def __init__(self, x, y, w, h, options, callback):
        self.rect = pygame.Rect(x, y, w, h)
        self.options = options
        self.callback = callback
        self.selected = 0
        self.open = False
        self.hovered = False
    
    def draw(self, surface, font):
        color = (90, 90, 100) if self.hovered else (70, 70, 80)
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        
        text = font.render(self.options[self.selected], True, (200, 200, 200))
        surface.blit(text, (self.rect.x + 5, self.rect.centery - 10))
        
        if self.open:
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i+1)*self.rect.h, self.rect.w, self.rect.h)
                pygame.draw.rect(surface, (60, 60, 70), opt_rect)
                opt_text = font.render(opt, True, (200, 200, 200))
                surface.blit(opt_text, (opt_rect.x + 5, opt_rect.centery - 10))
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.open = not self.open
            elif self.open:
                for i in range(len(self.options)):
                    opt_rect = pygame.Rect(self.rect.x, self.rect.y + (i+1)*self.rect.h, self.rect.w, self.rect.h)
                    if opt_rect.collidepoint(event.pos):
                        self.selected = i
                        self.open = False
                        self.callback(i)
                        break
                self.open = False


class SpeedPanel:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.algorithms = {}
        self.current_time = 0
    
    def set_time(self, algorithm_name: str, time_ms: float):
        self.algorithms[algorithm_name] = time_ms
        self.current_time = time_ms
    
    def draw(self, surface, font):
        title = font.render("执行时间 (ms)", True, (200, 200, 200))
        surface.blit(title, (self.x, self.y))
        
        y = self.y + 30
        for name, t in self.algorithms.items():
            color = (100, 255, 100) if t < 10 else (255, 200, 100) if t < 50 else (255, 100, 100)
            text = font.render(f"{name}: {t:.2f}ms", True, color)
            surface.blit(text, (self.x, y))
            y += 25


class VisualizationArea:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.current_viz = None
    
    def set_visualization(self, viz: dict):
        self.current_viz = viz
    
    def draw(self, surface, font, small_font):
        pygame.draw.rect(surface, (30, 30, 40), (self.x, self.y, self.w, self.h))
        
        if not self.current_viz:
            return
        
        y = self.y + 10
        title = font.render(self.current_viz.get("title", ""), True, (255, 255, 100))
        surface.blit(title, (self.x + 10, y))
        y += 30
        
        desc = small_font.render(self.current_viz.get("description", ""), True, (180, 180, 180))
        surface.blit(desc, (self.x + 10, y))
        y += 25
        
        code = small_font.render(self.current_viz.get("code", ""), True, (150, 200, 150))
        surface.blit(code, (self.x + 10, y))
        y += 25
        
        complexity = small_font.render(f"复杂度: {self.current_viz.get('complexity', '')}", True, (200, 150, 200))
        surface.blit(complexity, (self.x + 10, y))


class NumberInput:
    def __init__(self, x, y, w, h, label, default=60):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.text = str(default)
        self.active = False
    
    def draw(self, surface, font):
        label_surf = font.render(self.label, True, (200, 200, 200))
        surface.blit(label_surf, (self.rect.x, self.rect.y - 18))
        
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
            elif event.unicode.isdigit():
                self.text += event.unicode
    
    def get_value(self):
        return int(self.text) if self.text.isdigit() else 60

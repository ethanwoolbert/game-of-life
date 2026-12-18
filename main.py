"""Pygame front end for the Game of Life engine in life.py."""
import math

import pygame

from life import Life
from patterns import PATTERNS, rotate

WIDTH = 1000
MAX_HEIGHT = 920
CELL_SIZE = 20  # starting zoom, in pixels per cell
MIN_CELL_SIZE, MAX_CELL_SIZE = 3, 40
ZOOM_STEP = 1.15
SCROLL_PIXELS = 20  # how far one scroll notch pans
MARGIN = 24
RANDOM_MAX = 100  # widest random patch, in cells, to keep the frame rate up
HEADER = 152
SCREEN_MARGIN = 100  # room for the menu bar, title bar and Dock
SPEEDS = (1, 2, 5, 10, 20, 30)  # generations per second
FPS = 60

BACKGROUND = (17, 19, 24)
BOARD = (27, 30, 38)
GRID_LINE = (39, 43, 54)
ALIVE = (94, 234, 172)
BUTTON = (39, 43, 54)
BUTTON_HOVER = (58, 64, 80)
ACCENT = (52, 160, 120)
ACCENT_HOVER = (64, 186, 141)
TEXT = (236, 239, 244)
MUTED = (139, 147, 165)


class Button:
    def __init__(self, x, width, label, action, accent=False, y=16, selected=None):
        self.rect = pygame.Rect(x, y, width, 40)
        self.selected = selected or (lambda: False)
        self.label = label  # a string, or a function returning one
        self.action = action
        self.accent = accent

    def draw(self, surface, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        if self.accent or self.selected():
            color = ACCENT_HOVER if hovered else ACCENT
        else:
            color = BUTTON_HOVER if hovered else BUTTON
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        label = self.label() if callable(self.label) else self.label
        text = font.render(label, True, TEXT)
        surface.blit(text, text.get_rect(center=self.rect.center))


class App:
    def __init__(self, screen_height):
        height = min(MAX_HEIGHT, screen_height - SCREEN_MARGIN)
        self.size = (WIDTH, height)
        self.board = pygame.Rect(MARGIN, HEADER, WIDTH - 2 * MARGIN, height - HEADER - MARGIN)
        self.life = Life()

        # The camera: zoom level, and the plane position at the board's top-left corner
        self.cell = CELL_SIZE
        self.view_x = 0.0
        self.view_y = 0.0
        self.pan_from = None  # mouse position while dragging the view

        self.playing = False
        self.speed = 2  # index into SPEEDS
        self.elapsed = 0.0
        self.paint = None  # True or False while dragging on the board
        self.last_painted = None
        self.pattern_name = None  # the pattern waiting to be pasted, if any
        self.pattern = frozenset()
        self.buttons = self.make_buttons() + self.make_pattern_buttons()
        self.font = pygame.font.SysFont("helveticaneue,arial", 17)

    def make_buttons(self):
        specs = [
            (110, lambda: "Pause" if self.playing else "Play", self.toggle_playing),
            (80, "Step", self.step),
            (100, "Random", self.randomize),
            (80, "Clear", self.clear),
            (90, "Center", self.center),
            (40, "-", lambda: self.change_speed(-1)),
            (90, lambda: f"{SPEEDS[self.speed]} gen/s", self.cycle_speed),
            (40, "+", lambda: self.change_speed(1)),
        ]
        gap = 8
        x = (self.size[0] - sum(w for w, _, _ in specs) - gap * (len(specs) - 1)) // 2
        buttons = []
        for width, label, action in specs:
            buttons.append(Button(x, width, label, action, accent=not buttons))
            x += width + gap
        return buttons

    def make_pattern_buttons(self):
        font = pygame.font.SysFont("helveticaneue,arial", 17)
        widths = [font.size(name)[0] + 20 for name in PATTERNS]
        gap = 6
        x = (self.size[0] - sum(widths) - gap * (len(widths) - 1)) // 2
        buttons = []
        for name, width in zip(PATTERNS, widths):
            buttons.append(Button(x, width, name, lambda n=name: self.select_pattern(n), y=64,
                                  selected=lambda n=name: self.pattern_name == n))
            x += width + gap
        return buttons

    # Actions

    def select_pattern(self, name):
        """Pick a pattern to paste. Picking it again puts it away."""
        if name is None or name == self.pattern_name:
            self.pattern_name, self.pattern = None, frozenset()
        else:
            self.pattern_name, self.pattern = name, PATTERNS[name]

    def rotate_pattern(self):
        if self.pattern:
            self.pattern = rotate(self.pattern)

    def pattern_cells(self, pos):
        """Where the selected pattern would land if centered on the mouse."""
        x, y = self.cell_at(pos)
        x -= max(px for px, _ in self.pattern) // 2
        y -= max(py for _, py in self.pattern) // 2
        return [(x + px, y + py) for px, py in self.pattern]

    def toggle_playing(self):
        self.playing = not self.playing
        self.elapsed = 0.0

    def step(self):
        self.playing = False
        self.life.step()

    def randomize(self):
        """Fill the middle of the view."""
        left, top = self.cell_at(self.board.topleft)
        right, bottom = self.cell_at((self.board.right - 1, self.board.bottom - 1))
        cols, rows = right - left + 1, bottom - top + 1
        width, height = min(cols, RANDOM_MAX), min(rows, RANDOM_MAX)
        self.life.randomize(left + (cols - width) // 2, top + (rows - height) // 2, width, height)

    def clear(self):
        self.playing = False
        self.life.clear()

    def change_speed(self, delta):
        self.speed = max(0, min(len(SPEEDS) - 1, self.speed + delta))

    def cycle_speed(self):
        self.speed = (self.speed + 1) % len(SPEEDS)

    # Camera

    def pan(self, dx, dy):
        """Move the view by a distance in pixels."""
        self.view_x += dx / self.cell
        self.view_y += dy / self.cell

    def zoom(self, steps, anchor=None):
        """Zoom in or out, keeping the plane point under the anchor in place."""
        ax, ay = anchor or self.board.center
        dx, dy = ax - self.board.left, ay - self.board.top
        x, y = self.view_x + dx / self.cell, self.view_y + dy / self.cell
        # Center can zoom out past the usual minimum; don't snap back from there
        smallest = min(MIN_CELL_SIZE, self.cell)
        self.cell = max(smallest, min(MAX_CELL_SIZE, self.cell * ZOOM_STEP ** steps))
        self.view_x, self.view_y = x - dx / self.cell, y - dy / self.cell

    def center(self):
        """Fit every live cell on screen, zooming out as far as that takes."""
        cells = self.life.live_cells or {(0, 0)}
        xs, ys = [x for x, _ in cells], [y for _, y in cells]
        # The extra 4 cells leave a margin around the pattern
        self.cell = min(CELL_SIZE,
                        self.board.width / (max(xs) - min(xs) + 5),
                        self.board.height / (max(ys) - min(ys) + 5))
        self.view_x = (min(xs) + max(xs) + 1) / 2 - self.board.width / self.cell / 2
        self.view_y = (min(ys) + max(ys) + 1) / 2 - self.board.height / self.cell / 2

    # Input

    def cell_at(self, pos):
        return (math.floor(self.view_x + (pos[0] - self.board.left) / self.cell),
                math.floor(self.view_y + (pos[1] - self.board.top) / self.cell))

    def paint_to(self, pos):
        """Paint from the last painted cell to pos, so fast drags leave no gaps."""
        if not self.board.collidepoint(pos):
            self.last_painted = None
            return
        x1, y1 = self.cell_at(pos)
        x0, y0 = self.last_painted or (x1, y1)
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            self.life.set(round(x0 + (x1 - x0) * i / steps),
                          round(y0 + (y1 - y0) * i / steps), self.paint)
        self.last_painted = (x1, y1)

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.board.collidepoint(event.pos) and self.pattern:
                for x, y in self.pattern_cells(event.pos):
                    self.life.set(x, y)
            elif self.board.collidepoint(event.pos):
                self.paint = not self.life.is_alive(*self.cell_at(event.pos))
                self.last_painted = None
                self.paint_to(event.pos)
            else:
                for button in self.buttons:
                    if button.rect.collidepoint(event.pos):
                        button.action()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (2, 3):
            if self.board.collidepoint(event.pos):
                self.pan_from = event.pos
        elif event.type == pygame.MOUSEMOTION and self.pan_from is not None:
            self.pan(self.pan_from[0] - event.pos[0], self.pan_from[1] - event.pos[1])
            self.pan_from = event.pos
        elif event.type == pygame.MOUSEMOTION and self.paint is not None:
            self.paint_to(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button in (2, 3):
            self.pan_from = None
        elif event.type == pygame.MOUSEWHEEL:
            x = getattr(event, "precise_x", event.x)
            y = getattr(event, "precise_y", event.y)
            if event.flipped:  # undo "natural scrolling" to get the physical direction
                x, y = -x, -y
            if pygame.key.get_mods() & (pygame.KMOD_META | pygame.KMOD_CTRL):
                self.zoom(y, pygame.mouse.get_pos())
            else:
                self.pan(x * SCROLL_PIXELS, -y * SCROLL_PIXELS)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.paint = None
        elif event.type == pygame.KEYDOWN:
            actions = {
                pygame.K_SPACE: self.toggle_playing,
                pygame.K_RIGHT: self.step,
                pygame.K_r: self.randomize,
                pygame.K_c: self.clear,
                pygame.K_f: self.center,
                pygame.K_q: self.rotate_pattern,
                pygame.K_ESCAPE: lambda: self.select_pattern(None),
                pygame.K_EQUALS: lambda: self.zoom(1),
                pygame.K_MINUS: lambda: self.zoom(-1),
                pygame.K_UP: lambda: self.change_speed(1),
                pygame.K_DOWN: lambda: self.change_speed(-1),
            }
            if event.key in actions:
                actions[event.key]()

    # Frame

    def update(self, seconds):
        if not self.playing:
            return
        self.elapsed += seconds
        interval = 1 / SPEEDS[self.speed]
        if self.elapsed >= interval:
            # Keep the leftover time so the average rate stays on target,
            # but never queue up extra steps after a stall.
            self.elapsed %= interval
            self.life.step()

    def draw(self, surface, mouse_pos):
        surface.fill(BACKGROUND)
        for button in self.buttons:
            button.draw(surface, self.font, mouse_pos)

        if self.pattern_name:
            hint = f"Click to paste {self.pattern_name}    Q: rotate    Esc: done"
        else:
            hint = "Right-drag or scroll: move    Cmd+scroll: zoom    F: fit all"
        status = f"Generation {self.life.generation}    Population {self.life.population}    {hint}"
        text = self.font.render(status, True, MUTED)
        surface.blit(text, text.get_rect(center=(self.size[0] // 2, 128)))
        self.draw_board(surface, mouse_pos)

    def draw_board(self, surface, mouse_pos):
        board, size = self.board, self.cell
        pygame.draw.rect(surface, BOARD, board)
        surface.set_clip(board)

        # Screen position of plane coordinate (x, y), rounded so cells line up with the grid
        def screen_x(x):
            return board.left + math.floor((x - self.view_x) * size)

        def screen_y(y):
            return board.top + math.floor((y - self.view_y) * size)

        left, top = self.cell_at(board.topleft)
        right, bottom = self.cell_at(board.bottomright)

        if size >= 6:  # grid lines would swamp the cells when zoomed far out
            for x in range(left, right + 1):
                pygame.draw.line(surface, GRID_LINE, (screen_x(x), board.top), (screen_x(x), board.bottom))
            for y in range(top, bottom + 1):
                pygame.draw.line(surface, GRID_LINE, (board.left, screen_y(y)), (board.right, screen_y(y)))

        gap, radius = (1, 3) if size >= 6 else (0, 0)
        for x, y in self.life.live_cells:
            if left <= x <= right and top <= y <= bottom:
                sx, sy = screen_x(x), screen_y(y)
                # At least 2px, so cells stay visible when zoomed far out
                rect = (sx + gap, sy + gap, max(2, screen_x(x + 1) - sx - gap),
                        max(2, screen_y(y + 1) - sy - gap))
                pygame.draw.rect(surface, ALIVE, rect, border_radius=radius)

        # Outline preview of the pattern under the mouse
        if self.pattern and board.collidepoint(mouse_pos):
            for x, y in self.pattern_cells(mouse_pos):
                rect = (screen_x(x), screen_y(y), max(2, screen_x(x + 1) - screen_x(x)),
                        max(2, screen_y(y + 1) - screen_y(y)))
                pygame.draw.rect(surface, TEXT, rect, width=1)
        surface.set_clip(None)


def main():
    pygame.init()
    app = App(pygame.display.Info().current_h)
    screen = pygame.display.set_mode(app.size)
    pygame.display.set_caption("Conway's Game of Life")
    clock = pygame.time.Clock()

    running = True
    while running:
        seconds = clock.tick(FPS) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                app.handle(event)
        app.update(seconds)
        app.draw(screen, pygame.mouse.get_pos())
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()

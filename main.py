"""Pygame front end for the Game of Life engine in life.py."""
import pygame

from life import Life

GRID_CELLS = 40
MAX_CELL_SIZE = 20
MIN_WIDTH = 640
MARGIN = 24
HEADER = 100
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
    def __init__(self, x, width, label, action, accent=False):
        self.rect = pygame.Rect(x, 16, width, 40)
        self.label = label  # a string, or a function returning one
        self.action = action
        self.accent = accent

    def draw(self, surface, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        if self.accent:
            color = ACCENT_HOVER if hovered else ACCENT
        else:
            color = BUTTON_HOVER if hovered else BUTTON
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        label = self.label() if callable(self.label) else self.label
        text = font.render(label, True, TEXT)
        surface.blit(text, text.get_rect(center=self.rect.center))


class App:
    def __init__(self, screen_height):
        available = screen_height - SCREEN_MARGIN - HEADER - MARGIN
        self.cell = max(4, min(MAX_CELL_SIZE, available // GRID_CELLS))
        self.life = Life(GRID_CELLS, GRID_CELLS)

        board = GRID_CELLS * self.cell
        width = max(MIN_WIDTH, board + 2 * MARGIN)
        self.size = (width, HEADER + board + MARGIN)
        self.board = pygame.Rect((width - board) // 2, HEADER, board, board)

        self.playing = False
        self.speed = 2  # index into SPEEDS
        self.elapsed = 0.0
        self.paint = None  # True or False while dragging on the board
        self.last_painted = None
        self.buttons = self.make_buttons()
        self.font = pygame.font.SysFont("helveticaneue,arial", 17)

    def make_buttons(self):
        specs = [
            (110, lambda: "Pause" if self.playing else "Play", self.toggle_playing),
            (80, "Step", self.step),
            (100, "Random", self.randomize),
            (80, "Clear", self.clear),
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

    # Actions

    def toggle_playing(self):
        self.playing = not self.playing
        self.elapsed = 0.0

    def step(self):
        self.playing = False
        self.life.step()

    def randomize(self):
        self.life.randomize()

    def clear(self):
        self.playing = False
        self.life.clear()

    def change_speed(self, delta):
        self.speed = max(0, min(len(SPEEDS) - 1, self.speed + delta))

    def cycle_speed(self):
        self.speed = (self.speed + 1) % len(SPEEDS)

    # Input

    def cell_at(self, pos):
        return ((pos[0] - self.board.left) // self.cell,
                (pos[1] - self.board.top) // self.cell)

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
            if self.board.collidepoint(event.pos):
                self.paint = not self.life.is_alive(*self.cell_at(event.pos))
                self.last_painted = None
                self.paint_to(event.pos)
            else:
                for button in self.buttons:
                    if button.rect.collidepoint(event.pos):
                        button.action()
        elif event.type == pygame.MOUSEMOTION and self.paint is not None:
            self.paint_to(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.paint = None
        elif event.type == pygame.KEYDOWN:
            actions = {
                pygame.K_SPACE: self.toggle_playing,
                pygame.K_RIGHT: self.step,
                pygame.K_r: self.randomize,
                pygame.K_c: self.clear,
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

        status = (f"Generation {self.life.generation}    Population {self.life.population}"
                  "    Space: play/pause    Right arrow: step")
        text = self.font.render(status, True, MUTED)
        surface.blit(text, text.get_rect(center=(self.size[0] // 2, 78)))

        pygame.draw.rect(surface, BOARD, self.board)
        for i in range(GRID_CELLS + 1):
            offset = i * self.cell
            x, y = self.board.left + offset, self.board.top + offset
            pygame.draw.line(surface, GRID_LINE, (x, self.board.top), (x, self.board.bottom))
            pygame.draw.line(surface, GRID_LINE, (self.board.left, y), (self.board.right, y))
        for x, y in self.life.live_cells:
            rect = (self.board.left + x * self.cell + 1, self.board.top + y * self.cell + 1,
                    self.cell - 1, self.cell - 1)
            pygame.draw.rect(surface, ALIVE, rect, border_radius=3)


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

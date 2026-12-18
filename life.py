"""Conway's Game of Life on a wrapping grid. Pure Python, no UI code."""
import random
from collections import Counter

NEIGHBOR_OFFSETS = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)


class Life:
    """The board is stored as a set of live (x, y) cells."""

    def __init__(self, cols=40, rows=40, live=()):
        if cols < 3 or rows < 3:
            raise ValueError("the grid must be at least 3x3")
        self.cols = cols
        self.rows = rows
        self.generation = 0
        self._live = set()
        for x, y in live:
            self.set(x, y)

    @property
    def live_cells(self):
        return frozenset(self._live)

    @property
    def population(self):
        return len(self._live)

    def is_alive(self, x, y):
        return (x % self.cols, y % self.rows) in self._live

    def set(self, x, y, alive=True):
        cell = (x % self.cols, y % self.rows)
        if alive:
            self._live.add(cell)
        else:
            self._live.discard(cell)

    def clear(self):
        self._live.clear()
        self.generation = 0

    def randomize(self, density=0.25, rng=random):
        self.clear()
        self._live = {(x, y) for x in range(self.cols) for y in range(self.rows)
                      if rng.random() < density}

    def step(self):
        """Advance one generation."""
        counts = Counter(
            ((x + dx) % self.cols, (y + dy) % self.rows)
            for x, y in self._live
            for dx, dy in NEIGHBOR_OFFSETS
        )
        self._live = {cell for cell, n in counts.items()
                      if n == 3 or (n == 2 and cell in self._live)}
        self.generation += 1

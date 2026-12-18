"""Conway's Game of Life on an unbounded plane. Pure Python, no UI code."""
import random
from collections import Counter

NEIGHBOR_OFFSETS = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)


class Life:
    """The plane is stored as a set of live (x, y) cells, so it has no edges."""

    def __init__(self, live=()):
        self.generation = 0
        self._live = set(live)

    @property
    def live_cells(self):
        return frozenset(self._live)

    @property
    def population(self):
        return len(self._live)

    def is_alive(self, x, y):
        return (x, y) in self._live

    def set(self, x, y, alive=True):
        if alive:
            self._live.add((x, y))
        else:
            self._live.discard((x, y))

    def clear(self):
        self._live.clear()
        self.generation = 0

    def randomize(self, left, top, cols, rows, density=0.25, rng=random):
        """Replace everything with random cells inside the given rectangle."""
        self.clear()
        self._live = {(x, y)
                      for x in range(left, left + cols)
                      for y in range(top, top + rows)
                      if rng.random() < density}

    def step(self):
        """Advance one generation."""
        counts = Counter(
            (x + dx, y + dy)
            for x, y in self._live
            for dx, dy in NEIGHBOR_OFFSETS
        )
        self._live = {cell for cell, n in counts.items()
                      if n == 3 or (n == 2 and cell in self._live)}
        self.generation += 1

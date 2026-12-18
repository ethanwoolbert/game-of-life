import unittest

from life import Life
from patterns import PATTERNS, rotate


def run(cells, generations):
    life = Life(cells)
    for _ in range(generations):
        life.step()
    return life


def shifted(cells, dx, dy):
    return {(x + dx, y + dy) for x, y in cells}


class PatternTest(unittest.TestCase):
    def test_oscillators_have_their_periods(self):
        periods = {"Blinker": 2, "Toad": 2, "Beacon": 2, "Pulsar": 3, "Pentadecathlon": 15}
        for name, period in periods.items():
            with self.subTest(name):
                cells = PATTERNS[name]
                self.assertEqual(run(cells, period).live_cells, cells)
                self.assertNotEqual(run(cells, 1).live_cells, cells)

    def test_spaceships_move(self):
        glider, lwss = PATTERNS["Glider"], PATTERNS["LWSS"]
        self.assertEqual(run(glider, 4).live_cells, shifted(glider, 1, 1))
        self.assertEqual(run(lwss, 4).live_cells, shifted(lwss, -2, 0))

    def test_gun_fires_a_glider_every_30_generations(self):
        gun = PATTERNS["Glider gun"]
        self.assertEqual(run(gun, 60).population - run(gun, 30).population, 5)

    def test_long_lived_patterns_reach_their_known_populations(self):
        self.assertEqual(run(PATTERNS["R-pentomino"], 1103).population, 116)
        self.assertEqual(run(PATTERNS["Acorn"], 5206).population, 633)

    def test_four_rotations_are_the_original(self):
        for name, cells in PATTERNS.items():
            with self.subTest(name):
                self.assertEqual(rotate(rotate(rotate(rotate(cells)))), cells)


if __name__ == "__main__":
    unittest.main()

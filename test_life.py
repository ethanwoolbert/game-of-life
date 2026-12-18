import unittest

from life import Life


class LifeTest(unittest.TestCase):
    def test_blinker_oscillates(self):
        start = {(4, 5), (5, 5), (6, 5)}
        life = Life(live=start)
        life.step()
        self.assertEqual(life.live_cells, {(5, 4), (5, 5), (5, 6)})
        life.step()
        self.assertEqual(life.live_cells, start)

    def test_block_is_still(self):
        block = {(1, 1), (1, 2), (2, 1), (2, 2)}
        life = Life(live=block)
        life.step()
        self.assertEqual(life.live_cells, block)

    def test_glider_travels_without_limit(self):
        glider = {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}
        life = Life(glider)
        for _ in range(400):  # one cell diagonally every 4 generations
            life.step()
        self.assertEqual(life.live_cells, {(x + 100, y + 100) for x, y in glider})

    def test_negative_coordinates(self):
        life = Life({(-10**12 - 1, -5), (-10**12, -5), (-10**12 + 1, -5)})
        life.step()
        self.assertEqual(life.live_cells, {(-10**12, y) for y in (-6, -5, -4)})

    def test_clear_resets_generation(self):
        life = Life(live={(1, 1)})
        life.step()
        life.clear()
        self.assertEqual((life.population, life.generation), (0, 0))


if __name__ == "__main__":
    unittest.main()

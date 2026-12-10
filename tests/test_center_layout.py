import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from world.center_layout import build_spiral_center
from maze.maze_generate import generate_maze
import random


class SpiralCenterLayoutTests(unittest.TestCase):
    def make_layout(self, width=51, height=51):
        layout = [['#' for _ in range(width)] for _ in range(height)]
        for row in range(1, height - 1, 2):
            for column in range(1, width - 1, 2):
                layout[row][column] = '.'
        return layout

    def test_exit_is_centered_on_right_boundary(self):
        layout = self.make_layout()
        result = build_spiral_center(layout)
        row, column = result["door_cell"]
        self.assertEqual(row, len(layout) // 2)
        self.assertEqual(column, len(layout[0]) - 1)
        self.assertEqual(layout[row][column], '.')

    def test_spiral_ends_at_accessible_altar(self):
        layout = self.make_layout()
        result = build_spiral_center(layout)
        self.assertGreater(len(result["spiral_path"]), 20)
        self.assertEqual(result["altar_cell"], result["spiral_path"][-1])
        for row, column in result["spiral_path"]:
            self.assertEqual(layout[row][column], '.')
        for first, second in zip(result["spiral_path"], result["spiral_path"][1:]):
            self.assertEqual(abs(first[0] - second[0]) + abs(first[1] - second[1]), 1)

    def test_center_reservation_contains_spiral_and_door(self):
        layout = self.make_layout()
        result = build_spiral_center(layout)
        self.assertTrue(set(result["spiral_path"]).issubset(result["cells"]))
        self.assertIn(result["door_cell"], result["cells"])

    def test_generated_maze_connects_spawn_to_spiral_and_exit(self):
        random.seed(23)
        layout = [list(row) for row in generate_maze(51, 51)]
        result = build_spiral_center(layout)
        start = (1, 1)
        queue = [start]
        reached = {start}
        for row, column in queue:
            for cell in ((row - 1, column), (row + 1, column),
                         (row, column - 1), (row, column + 1)):
                r, c = cell
                if (0 <= r < 51 and 0 <= c < 51
                        and layout[r][c] == '.' and cell not in reached):
                    reached.add(cell)
                    queue.append(cell)
        self.assertIn(result["altar_cell"], reached)
        self.assertIn(result["door_cell"], reached)


if __name__ == "__main__":
    unittest.main()

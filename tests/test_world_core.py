import random
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pygame

from maze.maze import Maze
from maze.maze_generate import generate_maze
from maze.maze_mutation import MazeMutation
from maze.pathfinding import PathFinding


class MazeCoreTests(unittest.TestCase):
    def setUp(self):
        random.seed(2026)
        self.maze = Maze(generate_maze(51, 51), 50)
        self.pathfinder = PathFinding(self.maze)
        self.start = (1, 1)
        self.reachable = self.pathfinder.get_reachable_cells(self.start)
        self.artifact_cell = max(self.reachable, key=self.reachable.get)

    def test_generated_maze_is_connected_from_spawn(self):
        self.assertIn(self.artifact_cell, self.reachable)
        self.assertGreater(len(self.reachable), 100)

    def test_open_neighbors_use_adjacent_cells(self):
        neighbors = self.maze.get_open_neighbors(*self.start)
        self.assertNotIn((3, 1), neighbors)
        self.assertTrue(all(abs(r - 1) + abs(c - 1) == 1 for r, c in neighbors))

    def test_permanent_region_rejects_mutations(self):
        cells = {(r, c) for r in range(5, 8) for c in range(5, 8)}
        self.maze.register_region("permanent_test", cells, mutations_enabled=False)
        self.assertTrue(all(not self.maze.is_mutable(r, c) for r, c in cells))

    def test_region_exposes_special_zone_rules(self):
        cells = {(r, c) for r in range(5, 8) for c in range(5, 8)}
        self.maze.register_region(
            "light_zone", cells, mutations_enabled=False,
            light_unlimited=True, region_type="light"
        )
        self.assertTrue(self.maze.is_light_unlimited_at(6, 6))
        self.assertFalse(self.maze.is_energy_unlimited_at(6, 6))
        self.assertFalse(self.maze.is_mutable(6, 6))

    def test_layout_revision_changes_only_when_layout_changes(self):
        revision = self.maze.revision
        self.assertFalse(self.maze.set_cell(1, 1, '.'))
        self.assertEqual(self.maze.revision, revision)
        wall = next(
            (r, c) for r in range(1, self.maze.height - 1)
            for c in range(1, self.maze.width - 1)
            if self.maze.is_wall(r, c) and self.maze.is_mutable(r, c)
        )
        self.assertTrue(self.maze.set_cell(*wall, '.'))
        self.assertEqual(self.maze.revision, revision + 1)

    def test_mutations_preserve_artifact_path(self):
        player_position = pygame.Vector2(75, 75)
        mutation = MazeMutation(self.maze, player_safe_radius=80)
        for _ in range(30):
            mutation.update(3.1, player_position, 0, self.artifact_cell)
            self.assertTrue(self.pathfinder.has_path(self.start, self.artifact_cell))

    def test_mutation_intensity_increases_near_artifact(self):
        mutation = MazeMutation(self.maze)
        position = pygame.Vector2(75, 75)
        mutation.update(0.01, position, 1500, self.artifact_cell)
        far_interval = mutation.mutation_interval
        mutation.update(0.01, position, 0, self.artifact_cell)
        near_interval = mutation.mutation_interval
        self.assertLess(near_interval, far_interval)
        self.assertIn(mutation.mutation_size, (3, 5, 7))


if __name__ == "__main__":
    unittest.main()

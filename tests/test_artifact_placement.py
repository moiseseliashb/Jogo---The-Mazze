import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pygame
from entities.artifact import MotherArtifact
from maze.maze import Maze
from maze.maze_generate import generate_maze
from maze.pathfinding import PathFinding


class ArtifactPlacementTests(unittest.TestCase):
    def test_artifact_only_accepts_open_3x3_areas(self):
        random.seed(1042)
        maze = Maze(generate_maze(51, 51), 50)
        artifact = MotherArtifact(maze)

        # Cada célula aceite precisa de ter uma vizinhança 3x3 totalmente aberta.
        reachable = PathFinding(maze).get_reachable_cells((1, 1))
        open_areas = [cell for cell in reachable if artifact.is_open_area(cell)]
        self.assertGreater(len(open_areas), 0)
        for row, column in open_areas:
            for r in range(row - 1, row + 2):
                for c in range(column - 1, column + 2):
                    self.assertTrue(maze.is_open(r, c))

    def test_relocation_chooses_an_open_area(self):
        random.seed(2026)
        maze = Maze(generate_maze(51, 51), 50)
        artifact = MotherArtifact(maze)
        player_position = pygame.Vector2(75, 75)

        self.assertTrue(artifact.relocate(player_position))
        self.assertIsNotNone(artifact.cell)
        self.assertTrue(artifact.is_open_area(artifact.cell))


if __name__ == "__main__":
    unittest.main()

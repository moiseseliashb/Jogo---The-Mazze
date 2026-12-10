"""Mutações controladas: abrem passagens que criam ciclos, sem degradar o mapa."""
import random
import pygame
from maze.pathfinding import PathFinding
from config.maze_config import (
    MAZE_MUTATION_MIN_INTERVAL, MAZE_MUTATION_MAX_INTERVAL,
    MAZE_MUTATION_MIN_SIZE, MAZE_MUTATION_MAX_SIZE,
    MAZE_ARTIFACT_INFLUENCE_DISTANCE,
)


class MazeMutation:
    def __init__(self, maze, mutation_interval=3.0, mutation_size=3,
                 player_safe_radius=150, mutation_influence_radius=500,
                 min_reachable_ratio=0.85):
        self.maze = maze
        self.base_interval = mutation_interval
        self.mutation_interval = mutation_interval
        self.mutation_timer = 0.0
        self.mutation_size = mutation_size
        self.player_safe_radius = player_safe_radius
        self.mutation_influence_radius = mutation_influence_radius
        self.min_reachable_ratio = min_reachable_ratio
        self.artifact_influence_distance = MAZE_ARTIFACT_INFLUENCE_DISTANCE
        self.player_position = None
        self.artifact_cell = None
        self.enabled = True
        self.last_mutation_succeeded = False
        self.total_opened_cells = 0
        self.pathfinder = PathFinding(maze)

    def update(self, dt, player_position, artifact_distance, artifact_cell=None):
        self.player_position = pygame.Vector2(player_position)
        self.artifact_cell = artifact_cell
        if not self.enabled:
            return
        influence = self.get_artifact_influence(artifact_distance)
        self.mutation_interval = MAZE_MUTATION_MAX_INTERVAL - influence * (
            MAZE_MUTATION_MAX_INTERVAL - MAZE_MUTATION_MIN_INTERVAL)
        raw_size = MAZE_MUTATION_MIN_SIZE + influence * (
            MAZE_MUTATION_MAX_SIZE - MAZE_MUTATION_MIN_SIZE)
        self.mutation_size = int(round(raw_size))
        if self.mutation_size % 2 == 0:
            self.mutation_size += 1 if self.mutation_size < MAZE_MUTATION_MAX_SIZE else -1
        self.mutation_timer += max(0.0, dt)
        if self.mutation_timer >= self.mutation_interval:
            self.mutation_timer %= self.mutation_interval
            self.last_mutation_succeeded = self.mutate(self.mutation_size)

    def get_artifact_influence(self, distance):
        if distance is None or distance == float("inf"):
            return 0.0
        return max(0.0, min(1.0, 1.0 - distance / max(1.0, self.artifact_influence_distance)))

    def mutate(self, size=None, artifact_cell=None):
        if self.player_position is None:
            return False
        size = size or self.mutation_size
        artifact_cell = artifact_cell if artifact_cell is not None else self.artifact_cell
        center = self.choose_random_cell()
        if center is None:
            return False
        opened = 0
        candidates = self.create_region(center, size)
        random.shuffle(candidates)
        for row, column in candidates:
            if opened >= max(1, size):
                break
            if self.apply_safe_open((row, column), artifact_cell):
                opened += 1
        self.total_opened_cells += opened
        return opened > 0

    def choose_random_cell(self):
        cells, weights = [], []
        for row in range(1, self.maze.height - 1):
            for column in range(1, self.maze.width - 1):
                if (self.maze.is_mutable(row, column) and self.maze.is_wall(row, column)
                        and not self.is_near_player(row, column)
                        and self.is_loop_candidate(row, column)):
                    cells.append((row, column))
                    weights.append(max(0.01, self.get_mutation_weight(row, column)))
        return random.choices(cells, weights=weights, k=1)[0] if cells else None

    def create_region(self, center, size=None):
        size = size or self.mutation_size
        half = max(1, size // 2)
        cr, cc = center
        return [(r, c) for r in range(cr-half, cr+half+1)
                for c in range(cc-half, cc+half+1)
                if self.maze.is_mutable(r, c) and not self.is_near_player(r, c)]

    def is_loop_candidate(self, row, column):
        if not self.maze.is_wall(row, column) or not self.maze.is_mutable(row, column):
            return False
        horizontal = self.maze.is_open(row, column-1) and self.maze.is_open(row, column+1)
        vertical = self.maze.is_open(row-1, column) and self.maze.is_open(row+1, column)
        return horizontal or vertical

    def apply_safe_open(self, cell, artifact_cell=None):
        row, column = cell
        if not self.is_loop_candidate(row, column):
            return False
        player_cell = self.pathfinder.world_to_cell(self.player_position)
        if not self.maze.is_open(*player_cell):
            return False
        # Abrir uma parede entre dois corredores só acrescenta uma ligação.
        changed = self.maze.set_cell(row, column, '.')
        if not changed:
            return False
        if artifact_cell is not None and not self.pathfinder.has_path(player_cell, artifact_cell):
            self.maze.set_cell(row, column, '#')
            return False
        return True

    def get_mutation_weight(self, row, column):
        if self.player_position is None:
            return 1.0
        center = pygame.Vector2(column*self.maze.cell_size+self.maze.cell_size/2,
                                row*self.maze.cell_size+self.maze.cell_size/2)
        distance = center.distance_to(self.player_position)
        if distance <= self.player_safe_radius:
            return 0.0
        if distance <= self.mutation_influence_radius:
            return 3.0
        span = max(1.0, self.mutation_influence_radius-self.player_safe_radius)
        return 0.5 + min(1.0, (distance-self.player_safe_radius)/span)*2.5

    def is_near_player(self, row, column):
        if self.player_position is None:
            return False
        center = pygame.Vector2(column*self.maze.cell_size+self.maze.cell_size/2,
                                row*self.maze.cell_size+self.maze.cell_size/2)
        return center.distance_to(self.player_position) < self.player_safe_radius

    def enable(self):
        self.enabled = True

    def disable(self):
        self.enabled = False
        self.mutation_timer = 0.0

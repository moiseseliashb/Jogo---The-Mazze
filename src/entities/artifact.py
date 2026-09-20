import random
import pygame

from config.artifact_config import (
    ARTIFACT_RELOCATION_TIME,
    ARTIFACT_MIN_DISTANCE_RATIO,
    ARTIFACT_RADIUS,
    ARTIFACT_COLOR
)

from maze.pathfinding import PathFinding

class MotherArtifact:
    def __init__(self, maze):
        self.maze = maze
        self.pathfinder = PathFinding(maze)

        self.position = pygame.Vector2(0, 0)
        self.cell = None

        self.relocation_timer = 0.0

        self.radius = ARTIFACT_RADIUS
        self.color = ARTIFACT_COLOR

    
    def update(self, dt, player_position):
        self.relocation_timer += dt

        if self.relocation_timer >= ARTIFACT_RELOCATION_TIME:

            self.relocate(player_position)
            self.relocation_timer = 0.0

    
    def relocate(self, player_position):
        player_cell = self.pathfinder.world_to_cell(
            player_position
        )

        reachable_cells = self.pathfinder.get_reachable_cells(
            player_cell
        )

        if not reachable_cells:
            return False

        max_distance = max(
            reachable_cells.values()
        )

        minimum_distance = (
            max_distance * ARTIFACT_MIN_DISTANCE_RATIO
        )

        candidates = []

        for cell, distante in reachable_cells.items():
            if cell == self.cell:
                continue

            if distante >= minimum_distance:
                candidates.append(cell)

        
        if not candidates:

            candidates = [
                cell for cell in reachable_cells if cell != self.cell
            ]
        
        if not candidates:
            return False
        
        self.cell = random.choice(candidates)

        row, column = self.cell

        self.position = pygame.Vector2(
            column * self.maze.cell_size + self.maze.cell_size / 2,

            row * self.maze.cell_size + self.maze.cell_size / 2
        )

        return True
    
    def get_distance_to_player(self, player_position):
        if self.cell is None:
            return float('inf')
        
        player_cell = self.pathfinder.world_to_cell(
            player_position
        )

        reachable_cells = self.pathfinder.get_reachable_cells(
            player_cell
        )

        if self.cell not in reachable_cells:
            return float('inf')
        
        return(
            reachable_cells[self.cell] * self.maze.cell_size
        )
    
    def draw(self, screen, camera_position):

        screen_position = (
            self.position - camera_position
        )

        position = (
            int(screen_position.x),
            int(screen_position.y)
        )

        pygame.draw.circle(
            screen,
            self.color,
            position,
            self.radius
        )

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            position,
            max(4, self.radius // 3)
        )
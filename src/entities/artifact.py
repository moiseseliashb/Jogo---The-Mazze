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
        self._distance_cache_key = None
        self._distance_cache_value = float("inf")

        self.radius = ARTIFACT_RADIUS
        self.color = ARTIFACT_COLOR
        self.interaction_radius = 58
        self.carried = False
        self._inventory_has_box = False
        self.reserved_cells = set()

    
    @property
    def interaction_prompt(self):
        # O texto é dinâmico: explica o requisito sem revelar mais história.
        return "Recolher Artefacto-Mãe [E]" if self._can_be_carried else "Precisas da Caixa da Luz"

    @property
    def _can_be_carried(self):
        return self._inventory_has_box

    def update(self, dt, player_position):
        if self.carried:
            return
        self.relocation_timer += dt

        if self.relocation_timer >= ARTIFACT_RELOCATION_TIME:

            self.relocate(player_position)
            self.relocation_timer = 0.0

    
    def relocate(self, player_position):
        if self.carried:
            return False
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

        # O Artefato-Mãe só pode surgir em espaços abertos: nunca em
        # corredores estreitos, becos ou células isoladas. O gerador já cria
        # pequenas praças/centros; exigimos uma área 3x3 completamente livre.
        open_area_cells = [
            cell
            for cell in reachable_cells
            if cell != self.cell
            and cell not in self.reserved_cells
            and self.is_open_area(cell)
            and all((cell[0] + dr, cell[1] + dc) not in self.reserved_cells
                    for dr in (-1, 0, 1) for dc in (-1, 0, 1))
        ]

        if not open_area_cells:
            # Não colocamos o artefato num corredor como alternativa.
            return False

        candidates = [
            cell for cell in open_area_cells
            if reachable_cells[cell] >= minimum_distance
        ]

        # Se não houver uma praça suficientemente distante, escolhemos
        # outra praça válida. Nunca fazemos fallback para corredores.
        if not candidates:
            candidates = open_area_cells
        
        self.cell = random.choice(candidates)
        self._distance_cache_key = None

        row, column = self.cell

        self.position = pygame.Vector2(
            column * self.maze.cell_size + self.maze.cell_size / 2,

            row * self.maze.cell_size + self.maze.cell_size / 2
        )

        return True
    

    def is_open_area(self, cell):
        """True quando a célula está no centro de uma área livre 3x3.

        Esta regra mantém o artefato visível e acessível num espaço de
        permanência, em vez de o esconder num corredor de passagem.
        """
        row, column = cell

        for area_row in range(row - 1, row + 2):
            for area_column in range(column - 1, column + 2):
                if not self.maze.is_valid_cell(area_row, area_column):
                    return False
                if not self.maze.is_open(area_row, area_column):
                    return False

        return True

    def get_distance_to_player(self, player_position):
        if self.cell is None:
            return float("inf")

        player_cell = self.pathfinder.world_to_cell(player_position)
        cache_key = (player_cell, self.cell, self.maze.revision)
        if cache_key == self._distance_cache_key:
            return self._distance_cache_value

        reachable_cells = self.pathfinder.get_reachable_cells(player_cell)
        if self.cell not in reachable_cells:
            distance = float("inf")
        else:
            distance = reachable_cells[self.cell] * self.maze.cell_size

        self._distance_cache_key = cache_key
        self._distance_cache_value = distance
        return distance
    
    def interact(self, player, inventory):
        if self.carried or not inventory.has("light_box"):
            return False
        if not inventory.add("mother_artifact", name="Artefacto-Mãe"):
            return False
        self.carried = True
        self.cell = None
        self._inventory_has_box = True
        return True


    def reset_after_death(self, player_position):
        """Devolve o Artefacto-Mãe ao mundo quando o jogador renasce."""
        self.carried = False
        self._inventory_has_box = False
        self.cell = None
        self.relocation_timer = 0.0
        return self.relocate(player_position)

    def set_inventory_context(self, inventory):
        # Mantém o prompt sincronizado com o inventário sem acoplar o
        # sistema de interações à implementação concreta do inventário.
        self._inventory_has_box = inventory.has("light_box")

    def draw(self, screen, camera_position):
        if self.carried:
            return

        screen_position = (
            self.position - camera_position
        )

        position = (
            int(screen_position.x),
            int(screen_position.y)
        )

        # Halo dourado em camadas para dar ao artefacto uma presença própria.
        pygame.draw.circle(screen, (92, 61, 20), position, self.radius + 7)
        pygame.draw.circle(screen, (190, 132, 42), position, self.radius + 3)
        pygame.draw.circle(screen, self.color, position, self.radius)
        pygame.draw.circle(screen, (255, 248, 207), position, max(4, self.radius // 3))
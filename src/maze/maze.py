import pygame

from world.regions import RegionRegistry

from config.game_config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    GAME_TITLE
)

from config.maze_config import (
    MAZE_WIDTH,
    MAZE_HEIGHT,
    CELL_SIZE,
    MAZE_MUTATION_INTERVAL,
    MAZE_MUTATION_SIZE,
    MAZE_PLAYER_SAFE_RADIUS,
    MAZE_MUTATION_INFLUENCE_RADIUS,
    MAZE_MIN_REACHABLE_RATIO
)

class Maze:

    def __init__(self, layout, cell_size):

        self.layout = [list(row) for row in layout]

        self.cell_size = cell_size

        self.width = len(layout[0])
        self.height = len(layout)

        self.revision = 0
        self.walls = self._build_walls()
        # O registo define regras, não posições narrativas. A geografia será
        # preenchida quando as regiões da história forem especificadas.
        self.region_registry = RegionRegistry(self.width, self.height)

    # --------------------------------------------------
    # DESENHO
    # --------------------------------------------------

    def draw(self, surface, camera_position):

        # Descobre somente a região visível da tela.

        min_column = max(
            0,
            int(camera_position.x // self.cell_size)
        )

        max_column = min(
            self.width - 1,
            int(
                (camera_position.x + surface.get_width())
                // self.cell_size
            )
        )

        min_row = max(
            0,
            int(camera_position.y // self.cell_size)
        )

        max_row = min(
            self.height - 1,
            int(
                (camera_position.y + surface.get_height())
                // self.cell_size
            )
        )

        for row_index in range(
            min_row,
            max_row + 1
        ):

            for column_index in range(
                min_column,
                max_column + 1
            ):

                if self.layout[row_index][column_index] != '#':
                    continue

                world_x = column_index * self.cell_size
                world_y = row_index * self.cell_size

                screen_x = world_x - camera_position.x
                screen_y = world_y - camera_position.y

                # Pedra azul-acinzentada: a luz existente continua a revelar
                # o cenário, mas as paredes deixam de ser blocos brancos.
                pygame.draw.rect(
                    surface,
                    (31, 40, 54),
                    (int(screen_x), int(screen_y), self.cell_size, self.cell_size)
                )
                pygame.draw.rect(
                    surface,
                    (43, 55, 72),
                    (int(screen_x), int(screen_y), self.cell_size, self.cell_size),
                    1
                )

    # --------------------------------------------------
    # COLISÃO
    # --------------------------------------------------

    def collides_with_circle(self, position, radius):

        min_column = max(
            0,
            int((position.x - radius) // self.cell_size)
        )

        max_column = min(
            self.width - 1,
            int((position.x + radius) // self.cell_size)
        )

        min_row = max(
            0,
            int((position.y - radius) // self.cell_size)
        )

        max_row = min(
            self.height - 1,
            int((position.y + radius) // self.cell_size)
        )

        for row_index in range(
            min_row,
            max_row + 1
        ):

            for column_index in range(
                min_column,
                max_column + 1
            ):

                if self.layout[row_index][column_index] != '#':
                    continue

                wall_rect = pygame.Rect(
                    column_index * self.cell_size,
                    row_index * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )

                closest_x = max(
                    wall_rect.left,
                    min(position.x, wall_rect.right)
                )

                closest_y = max(
                    wall_rect.top,
                    min(position.y, wall_rect.bottom)
                )

                distance_squared = (
                    (position.x - closest_x) ** 2
                    +
                    (position.y - closest_y) ** 2
                )

                if distance_squared < radius ** 2:
                    return True

        return False

    # --------------------------------------------------
    # CONSTRUÇÃO DAS PAREDES
    # --------------------------------------------------

    def _build_walls(self):

        walls = []

        for row_index, row in enumerate(self.layout):

            for column_index, cell in enumerate(row):

                if cell != '#':
                    continue

                wall_rect = pygame.Rect(
                    column_index * self.cell_size,
                    row_index * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )

                walls.append(wall_rect)

        return walls

    
    def get_open_neighbors(self, row, column):
        neighbors = [
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1)
        ]

        open_neighbors = []

        for neighbors_row, neighbors_column in neighbors:

            if not self.is_valid_cell(
                neighbors_row,
                neighbors_column
                ):
                continue

            if self.is_open(
                neighbors_row,
                neighbors_column):
                open_neighbors.append(
                    (neighbors_row, neighbors_column)
                )
            
        return open_neighbors
    
    def count_open_neighbors(self, row, column):
        return len(
            self.get_open_neighbors(
                row,
                column
            )
        )
    
    def is_isolated(self, row, column):

        if not self.is_open(row, column):
            return False

        
        return (
            self.count_open_neighbors(
                row,
                column
            )
             == 0
        )

    
    def is_dead_end(self, row, column):

        if not self.is_open(row, column):
            return False

        return (
            self.count_open_neighbors(
                row,
                column
            )
            == 1
        )
    
    def get_structural_neighbors(
        self,
        row,
        column):

        cells = [
            (row, column),
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1)
        ]

        valid_cells = []

        for cell_row, cell_column in cells:

            if self.is_valid_cell(
                cell_row,
                cell_column):

                valid_cells.append(
                    (cell_row, cell_column)
                )
            
        
        return valid_cells




    # --------------------------------------------------
    # RAYCAST OTIMIZADO
    # --------------------------------------------------

    def raycast(self, start, end):

        closest_point = None
        closest_distance_squared = float('inf')

        # Área que o raio pode atravessar.
        #
        # Qualquer parede fora deste retângulo
        # não pode ser atingida pelo raio.

        min_column = max(
            0,
            int(min(start.x, end.x) // self.cell_size)
        )

        max_column = min(
            self.width - 1,
            int(max(start.x, end.x) // self.cell_size)
        )

        min_row = max(
            0,
            int(min(start.y, end.y) // self.cell_size)
        )

        max_row = min(
            self.height - 1,
            int(max(start.y, end.y) // self.cell_size)
        )

        for row_index in range(
            min_row,
            max_row + 1
        ):

            for column_index in range(
                min_column,
                max_column + 1
            ):

                if self.layout[row_index][column_index] != '#':
                    continue

                wall_rect = pygame.Rect(
                    column_index * self.cell_size,
                    row_index * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )

                clipped_line = wall_rect.clipline(
                    start,
                    end
                )

                if not clipped_line:
                    continue

                for point in clipped_line:

                    distance_squared = (
                        (start.x - point[0]) ** 2
                        +
                        (start.y - point[1]) ** 2
                    )

                    if distance_squared < closest_distance_squared:

                        closest_distance_squared = distance_squared

                        closest_point = pygame.Vector2(
                            point
                        )

        if closest_point is None:
            return pygame.Vector2(end)

        return closest_point

    # --------------------------------------------------
    # MUTATION
    # --------------------------------------------------

    def is_wall(self, row, column):

        if not self.is_valid_cell(row, column):
            return False

        return self.layout[row][column] == '#'

    def is_open(self, row, column):

        if not self.is_valid_cell(row, column):
            return False

        return self.layout[row][column] != '#'

    def is_valid_cell(self, row, column):

        return (
            0 <= row < self.height
            and
            0 <= column < self.width
        )

    def register_region(self, name, cells, mutations_enabled=False,
                        light_unlimited=False, energy_unlimited=False,
                        region_type="permanent"):
        """Regista uma região com regras próprias, sem escolher a sua localização."""
        return self.region_registry.register(
            name,
            cells,
            mutations_enabled=mutations_enabled,
            light_unlimited=light_unlimited,
            energy_unlimited=energy_unlimited,
            region_type=region_type,
        )

    def get_region_at(self, row, column):
        return self.region_registry.get_at(row, column)

    def get_region_property(self, row, column, property_name, default=False):
        region = self.get_region_at(row, column)
        return getattr(region, property_name, default) if region else default

    def is_region_mutable(self, row, column):
        return self.get_region_property(row, column, "mutations_enabled", True)

    def is_light_unlimited_at(self, row, column):
        return self.get_region_property(row, column, "light_unlimited", False)

    def is_energy_unlimited_at(self, row, column):
        return self.get_region_property(row, column, "energy_unlimited", False)

    def get_region_summary(self):
        """Resumo estável para HUD, debug e futura serialização do mundo."""
        return [
            {
                "name": region.name,
                "type": region.region_type,
                "cell_count": len(region.cells),
                "mutations_enabled": region.mutations_enabled,
                "light_unlimited": region.light_unlimited,
                "energy_unlimited": region.energy_unlimited,
            }
            for region in self.region_registry.all()
        ]

    def is_mutable(self, row, column):

        if not self.is_valid_cell(row, column):
            return False

        if row == 0 or row == self.height - 1:
            return False

        if column == 0 or column == self.width - 1:
            return False

        if not self.is_region_mutable(row, column):
            return False

        return True

    def set_cell(self, row, column, value):
        """Altera uma célula e invalida caches apenas quando há mudança real."""
        if value not in ('#', '.') or not self.is_mutable(row, column):
            return False
        if self.layout[row][column] == value:
            return False
        self.layout[row][column] = value
        self._mark_layout_changed()
        return True

    def set_cells(self, cells, value):
        if value not in ('#', '.'):
            return 0
        changed = []
        for row, column in set(cells):
            if (self.is_mutable(row, column)
                    and self.layout[row][column] != value):
                self.layout[row][column] = value
                changed.append((row, column))
        if changed:
            self._mark_layout_changed()
        return len(changed)

    def mutate_cells(self, cells, value):
        return self.set_cells(cells, value)

    def _mark_layout_changed(self):
        self.revision += 1
        self._rebuild_walls()

    def _rebuild_walls(self):
        self.walls = self._build_walls()

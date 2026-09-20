import pygame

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

        self.walls = self._build_walls()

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

                pygame.draw.rect(
                    surface,
                    (255, 255, 255),
                    (
                        int(screen_x),
                        int(screen_y),
                        self.cell_size,
                        self.cell_size
                    )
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
            (row + 2, column),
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

    def is_mutable(self, row, column):

        if not self.is_valid_cell(row, column):
            return False

        if row == 0 or row == self.height - 1:
            return False

        if column == 0 or column == self.width - 1:
            return False

        return True

    def set_cell(self, row, column, value):

        if value not in ('#', '.'):
            return

        if not self.is_mutable(row, column):
            return

        self.layout[row][column] = value

        self._rebuild_walls()

    def set_cells(self, cells, value):

        if value not in ('#', '.'):
            return

        valid_cells = []

        for row, column in cells:

            if self.is_mutable(row, column):
                valid_cells.append(
                    (row, column)
                )

        for row, column in valid_cells:
            self.layout[row][column] = value

        if valid_cells:
            self._rebuild_walls()

    def mutate_cells(self, cells, value):

        mutable_cells = []

        for row, column in cells:

            if self.is_mutable(row, column):
                mutable_cells.append(
                    (row, column)
                )

        if not mutable_cells:
            return

        self.set_cells(
            mutable_cells,
            value
        )

    def _rebuild_walls(self):

        self.walls = self._build_walls()
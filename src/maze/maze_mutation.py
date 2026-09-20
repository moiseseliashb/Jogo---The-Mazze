import random
import pygame

from maze.pathfinding import PathFinding


class MazeMutation:

    def __init__(
        self,
        maze,
        mutation_interval=3.0,
        mutation_size=3,
        player_safe_radius=150,
        mutation_influence_radius=500,
        min_reachable_ratio=0.85
    ):

        self.maze = maze

        self.mutation_interval = mutation_interval
        self.mutation_timer = 0.0

        self.mutation_size = mutation_size

        self.player_safe_radius = player_safe_radius
        self.mutation_influence_radius = (
            mutation_influence_radius
        )

        self.min_reachable_ratio = (
            min_reachable_ratio
        )

        self.player_position = None

        self.pathfinder = PathFinding(
            maze
        )

    def update(
        self,
        dt,
        player_position
    ):

        self.player_position = player_position

        self.mutation_timer += dt

        if self.mutation_timer < self.mutation_interval:
            return

        self.mutation_timer = 0.0

        self.mutate()

    # ----------------------------------------
    # Aplicação das alterações
    # ----------------------------------------

    def apply(self, cells, value):

        self.maze.mutate_cells(
            cells,
            value
        )

    def open_cells(self, cells):

        self.apply(
            cells,
            '.'
        )

    def close_cells(self, cells):

        self.apply(
            cells,
            '#'
        )

    def get_mutation_result(self, cells):

        result = {}

        for row, column in cells:

            if not self.maze.is_valid_cell(
                row,
                column
            ):
                continue

            if not self.maze.is_mutable(
                row,
                column
            ):
                continue

            if self.is_near_player(
                row,
                column
            ):
                continue

            if self.maze.is_wall(
                row,
                column
            ):
                result[(row, column)] = '.'

            else:
                result[(row, column)] = '#'

        return result

    # ----------------------------------------
    # Análise estrutural
    # ----------------------------------------

    def get_affected_cells(self, cells):

        affected_cells = set()

        for row, column in cells:

            structural_neighbors = (
                self.maze.get_structural_neighbors(
                    row,
                    column
                )
            )

            for neighbor in structural_neighbors:

                affected_cells.add(
                    neighbor
                )

        return affected_cells

    def would_create_isolated_cell(
        self,
        cells,
        mutation_result
    ):

        affected_cells = self.get_affected_cells(
            cells
        )

        for row, column in affected_cells:

            # --------------------------------
            # Estado da própria célula
            # --------------------------------

            if (row, column) in mutation_result:

                cell_value = mutation_result[
                    (row, column)
                ]

            else:

                cell_value = self.maze.layout[
                    row
                ][
                    column
                ]

            if cell_value == '#':
                continue

            # --------------------------------
            # Verificar os quatro vizinhos
            # --------------------------------

            open_neighbors = 0

            neighbors = [
                (row - 1, column),
                (row + 1, column),
                (row, column - 1),
                (row, column + 1)
            ]

            for neighbor_row, neighbor_column in neighbors:

                if not self.maze.is_valid_cell(
                    neighbor_row,
                    neighbor_column
                ):
                    continue

                if (
                    neighbor_row,
                    neighbor_column
                ) in mutation_result:

                    neighbor_value = mutation_result[
                        (
                            neighbor_row,
                            neighbor_column
                        )
                    ]

                else:

                    neighbor_value = self.maze.layout[
                        neighbor_row
                    ][
                        neighbor_column
                    ]

                if neighbor_value != '#':
                    open_neighbors += 1

            # --------------------------------
            # Célula aberta sem vizinhos
            # --------------------------------

            if open_neighbors == 0:
                return True

        return False

    # ----------------------------------------
    # Verificação prévia
    # ----------------------------------------

    def can_apply_mutation(self, cells):

        mutation_result = (
            self.get_mutation_result(
                cells
            )
        )

        if not mutation_result:
            return False

        if self.would_create_isolated_cell(
            cells,
            mutation_result
        ):
            return False

        return True

    # ----------------------------------------
    # Aplicação segura
    # ----------------------------------------

    def apply_mutation(self, cells):

        mutation_result = (
            self.get_mutation_result(
                cells
            )
        )

        if not mutation_result:
            return False

        cells_to_open = []
        cells_to_close = []

        for cell, value in mutation_result.items():

            if value == '.':
                cells_to_open.append(cell)

            else:
                cells_to_close.append(cell)

        self.open_cells(
            cells_to_open
        )

        self.close_cells(
            cells_to_close
        )

        return True

    # ----------------------------------------
    # Escolha das células
    # ----------------------------------------

    def get_mutable_cells(self):

        cells = []

        for row in range(
            self.maze.height
        ):

            for column in range(
                self.maze.width
            ):

                if not self.maze.is_mutable(
                    row,
                    column
                ):
                    continue

                if self.is_near_player(
                    row,
                    column
                ):
                    continue

                cells.append(
                    (row, column)
                )

        return cells

    def choose_random_cell(self):

        cells = self.get_mutable_cells()

        if not cells:
            return None

        weighted_cells = []

        for cell in cells:

            row, column = cell

            weight = self.get_mutation_weight(
                row,
                column
            )

            if weight <= 0:
                continue

            weighted_cells.append(
                (cell, weight)
            )

        if not weighted_cells:
            return None

        cells_only = [
            cell
            for cell, weight in weighted_cells
        ]

        weights_only = [
            weight
            for cell, weight in weighted_cells
        ]

        return random.choices(
            cells_only,
            weights=weights_only,
            k=1
        )[0]

    def get_mutation_weight(
        self,
        row,
        column
    ):

        if self.player_position is None:
            return 1.0

        cell_center = pygame.Vector2(
            column * self.maze.cell_size
            + self.maze.cell_size / 2,

            row * self.maze.cell_size
            + self.maze.cell_size / 2
        )

        distance = cell_center.distance_to(
            self.player_position
        )

        if distance <= self.player_safe_radius:
            return 0.0

        if distance <= self.mutation_influence_radius:
            return 3.0

        distance_ratio = (
            distance
            - self.player_safe_radius
        ) / (
            self.mutation_influence_radius
            - self.player_safe_radius
        )

        return 0.5 + distance_ratio * 2.5

    # ----------------------------------------
    # Regiões
    # ----------------------------------------

    def create_region(self, center):

        center_row, center_column = center

        cells = []

        half_size = (
            self.mutation_size // 2
        )

        for row in range(
            center_row - half_size,
            center_row + half_size + 1
        ):

            for column in range(
                center_column - half_size,
                center_column + half_size + 1
            ):

                if not self.maze.is_mutable(
                    row,
                    column
                ):
                    continue

                if self.is_near_player(
                    row,
                    column
                ):
                    continue

                cells.append(
                    (row, column)
                )

        return cells

    def choose_random_region(self):

        center = self.choose_random_cell()

        if center is None:
            return []

        return self.create_region(
            center
        )

    # ----------------------------------------
    # Jogador
    # ----------------------------------------

    def is_near_player(
        self,
        row,
        column
    ):

        if self.player_position is None:
            return False

        cell_center = pygame.Vector2(
            column * self.maze.cell_size
            + self.maze.cell_size / 2,

            row * self.maze.cell_size
            + self.maze.cell_size / 2
        )

        distance = cell_center.distance_to(
            self.player_position
        )

        return (
            distance < self.player_safe_radius
        )

    def get_player_cell(self):

        if self.player_position is None:
            return None

        return self.pathfinder.world_to_cell(
            self.player_position
        )

    # ----------------------------------------
    # Pathfinding
    # ----------------------------------------

    def find_distant_target(self, start):

        return self.pathfinder.get_farthest_cell(
            start
        )

    def get_reachable_area(self, start):

        return self.pathfinder.get_reachable_cells(
            start
        )

    def mutation_preserves_reachability(
        self,
        before_cells,
        after_cells
    ):

        if not before_cells:
            return False

        reachable_before = len(
            before_cells
        )

        reachable_after = len(
            after_cells
        )

        ratio = (
            reachable_after
            /
            reachable_before
        )

        return (
            ratio >= self.min_reachable_ratio
        )

    # ----------------------------------------
    # Teste da mutação
    # ----------------------------------------

    def test_mutation(self, cells):

        player_cell = self.get_player_cell()

        if player_cell is None:
            return False

        if not self.maze.is_open(
            *player_cell
        ):
            return False

        # --------------------------------
        # PRIMEIRA BARREIRA:
        # analisar antes de alterar
        # --------------------------------

        if not self.can_apply_mutation(
            cells
        ):
            return False

        reachable_before = (
            self.get_reachable_area(
                player_cell
            )
        )

        if not reachable_before:
            return False

        original_values = []

        for row, column in cells:

            original_values.append(
                (
                    row,
                    column,
                    self.maze.layout[row][column]
                )
            )

        # --------------------------------
        # Só agora aplicamos
        # --------------------------------

        self.apply_mutation(
            cells
        )

        # --------------------------------
        # SEGUNDA BARREIRA:
        # confirmar alcance
        # --------------------------------

        reachable_after = (
            self.get_reachable_area(
                player_cell
            )
        )

        mutation_is_valid = (
            self.mutation_preserves_reachability(
                reachable_before,
                reachable_after
            )
        )

        if mutation_is_valid:

            return True

        # --------------------------------
        # Última segurança:
        # rollback
        # --------------------------------

        self.rollback(
            original_values
        )

        return False

    def rollback(
        self,
        original_values
    ):

        for row, column, value in original_values:

            self.maze.layout[row][column] = value

        self.maze._rebuild_walls()

    # ----------------------------------------
    # Mutação principal
    # ----------------------------------------

    def mutate(self):

        cells = self.choose_random_region()

        if not cells:
            return

        self.test_mutation(
            cells
        )
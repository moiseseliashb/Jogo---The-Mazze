import random

from config.maze_config import (
    MAZE_CENTER_COUNT,
    MAZE_CENTER_MIN_DISTANCE,
    MAZE_LOOP_COUNT
)


def generate_maze(
    width=51,
    height=51
):

    if width < 5 or height < 5:

        raise ValueError(
            'O labirinto deve ser 5x5 ou maior.'
        )

    if width % 2 == 0 or height % 2 == 0:

        raise ValueError(
            'A largura e a altura do labirinto devem ser impares.'
        )

    # ----------------------------------------
    # 1. Criar tudo fechado
    # ----------------------------------------

    maze = [
        ['#' for _ in range(width)]
        for _ in range(height)
    ]

    start = (1, 1)

    maze[1][1] = '.'

    stack = [start]

    # ----------------------------------------
    # 2. Gerar o labirinto base
    # ----------------------------------------

    while stack:

        current_row, current_column = stack[-1]

        directions = [
            (-2, 0),
            (2, 0),
            (0, -2),
            (0, 2)
        ]

        random.shuffle(
            directions
        )

        carved = False

        for row_offset, column_offset in directions:

            next_row = (
                current_row
                +
                row_offset
            )

            next_column = (
                current_column
                +
                column_offset
            )

            if not (
                1 <= next_row < height - 1
                and
                1 <= next_column < width - 1
            ):
                continue

            if maze[next_row][next_column] != '#':
                continue

            wall_row = (
                current_row
                +
                next_row
            ) // 2

            wall_column = (
                current_column
                +
                next_column
            ) // 2

            maze[wall_row][wall_column] = '.'

            maze[next_row][next_column] = '.'

            stack.append(
                (
                    next_row,
                    next_column
                )
            )

            carved = True

            break

        if not carved:
            stack.pop()

    # ----------------------------------------
    # 3. Criar centros
    # ----------------------------------------

    create_centers(
        maze,
        center_count=MAZE_CENTER_COUNT,
        min_distance=MAZE_CENTER_MIN_DISTANCE
    )

    # ----------------------------------------
    # 4. Criar caminhos alternativos
    # ----------------------------------------

    create_loops(
        maze,
        loop_count=MAZE_LOOP_COUNT
    )

    return [
        ''.join(row)
        for row in maze
    ]


# ============================================
# CENTROS
# ============================================


def create_centers(
    maze,
    center_count,
    min_distance
):

    height = len(maze)
    width = len(maze[0])

    centers = []

    attempts = 0
    max_attempts = center_count * 50

    while (
        len(centers) < center_count
        and
        attempts < max_attempts
    ):

        attempts += 1

        row = random.randrange(
            3,
            height - 3,
            2
        )

        column = random.randrange(
            3,
            width - 3,
            2
        )

        candidate = (
            row,
            column
        )

        if not is_far_enough(
            candidate,
            centers,
            min_distance
        ):
            continue

        size = random.choice(
            [3, 3, 3, 5]
        )

        carve_center(
            maze,
            row,
            column,
            size
        )

        centers.append(
            candidate
        )


def is_far_enough(
    candidate,
    existing_centers,
    min_distance
):

    candidate_row, candidate_column = candidate

    for row, column in existing_centers:

        distance = (
            abs(
                candidate_row - row
            )
            +
            abs(
                candidate_column - column
            )
        )

        if distance < min_distance:

            return False

    return True


def carve_center(
    maze,
    center_row,
    center_column,
    size
):

    height = len(maze)
    width = len(maze[0])

    half_size = size // 2

    for row in range(
        center_row - half_size,
        center_row + half_size + 1
    ):

        for column in range(
            center_column - half_size,
            center_column + half_size + 1
        ):

            if row <= 0:
                continue

            if row >= height - 1:
                continue

            if column <= 0:
                continue

            if column >= width - 1:
                continue

            maze[row][column] = '.'


# ============================================
# CICLOS / CAMINHOS ALTERNATIVOS
# ============================================


def create_loops(
    maze,
    loop_count
):

    height = len(maze)
    width = len(maze[0])

    candidates = []

    # ----------------------------------------
    # Procurar paredes que podem virar
    # caminhos alternativos
    # ----------------------------------------

    for row in range(
        1,
        height - 1
    ):

        for column in range(
            1,
            width - 1
        ):

            if maze[row][column] != '#':
                continue

            # Parede vertical:
            #
            # . # .
            #
            if (
                maze[row][column - 1] == '.'
                and
                maze[row][column + 1] == '.'
            ):

                candidates.append(
                    (row, column)
                )

                continue

            # Parede horizontal:
            #
            # .
            # #
            # .
            #
            if (
                maze[row - 1][column] == '.'
                and
                maze[row + 1][column] == '.'
            ):

                candidates.append(
                    (row, column)
                )

    random.shuffle(
        candidates
    )

    opened = 0

    for row, column in candidates:

        if opened >= loop_count:
            break

        if maze[row][column] != '#':
            continue

        if not can_create_loop(
            maze,
            row,
            column
        ):
            continue

        maze[row][column] = '.'

        opened += 1


def can_create_loop(
    maze,
    row,
    column
):

    height = len(maze)
    width = len(maze[0])

    if not (
        0 < row < height - 1
        and
        0 < column < width - 1
    ):

        return False

    horizontal = (
        maze[row][column - 1] == '.'
        and
        maze[row][column + 1] == '.'
    )

    vertical = (
        maze[row - 1][column] == '.'
        and
        maze[row + 1][column] == '.'
    )

    return (
        horizontal
        or
        vertical
    )


# ============================================
# TAMANHO DAS CÉLULAS
# ============================================


def set_cell_size():

    return 50
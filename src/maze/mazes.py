import random

def generate_maze(width=51, height=51):
    if width < 5 or height < 5 :
        raise ValueError(
            'O labirinto deve ser 5x5'
        )
    
    if width % 2 == 0 or height % 2 == 0:
        raise ValueError(
            'A largura e a altura do labirinto devem ser impares.'
        )
    
    # A geração do labirinto começa tudo fechado

    maze = [
        ['#' for _ in range(width)]
        for _ in range(height)
    ]

    start = (1, 1)

    maze[1][1] = '.'

    stack = [start]

    while stack:
        current_row, current_column = stack[-1]

        neighbors = []

        directions = [
            (-2, 0), # top
            (2, 0), # bottom
            (0, -2), # left
            (0, 2) # direita
        ]

        random.shuffle(directions)
        carved = False

        for row_offset, column_offset in directions:

            next_row = current_row + row_offset
            next_column = current_column + column_offset

            if not (1 <= next_row < height - 1 and 1 <= next_column < width - 1):
                continue

            if maze[next_row][next_column] != '#':
                continue

            wall_row = (
                current_row + next_row
            ) // 2

            wall_column = (
                current_column + next_column
            ) // 2

            maze[wall_row][wall_column] = '.'
            maze[next_row][next_column] = '.'

            stack.append(
                (next_row, next_column)
            )
            
            carved = True

            break

        if not carved:
            stack.pop()
            
    return [''.join(row) for row in maze]



def set_cell_size():
    return 50



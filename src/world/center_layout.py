"""Constrói o Centro em espiral e a abertura na parede direita do labirinto."""


def build_spiral_center(layout, size=11):
    """Abre um corredor em espiral no extremo direito e uma saída a meio da parede.

    Retorna as células reservadas, a célula do altar e a célula da porta.
    A espiral termina no altar; um corredor curto liga o altar à porta final.
    """
    height = len(layout)
    width = len(layout[0])
    if size < 7 or size % 2 == 0 or height < size + 2 or width < size + 2:
        raise ValueError("O labirinto é demasiado pequeno para o Centro em espiral.")

    half = size // 2
    center_row = height // 2
    left = width - size - 2
    top = center_row - half
    right = left + size - 1
    bottom = top + size - 1

    reserved = {
        (row, column)
        for row in range(top, bottom + 1)
        for column in range(left, right + 1)
    }

    # Reserva a área e desenha um único caminho contínuo em espiral.
    for row, column in reserved:
        layout[row][column] = '#'

    path = []

    def append_cell(cell):
        if not path or path[-1] != cell:
            path.append(cell)

    # Corredor contínuo em espiral, com uma fiada de pedra entre voltas.
    t, b, l, r = top, bottom, left, right
    while t <= b and l <= r:
        for column in range(l, r + 1):
            append_cell((t, column))
        for row in range(t + 1, b + 1):
            append_cell((row, r))
        for column in range(r - 1, l, -1):
            append_cell((b, column))
        for row in range(b - 1, t + 1, -1):
            append_cell((row, l + 1))

        t += 2
        b -= 2
        l += 2
        r -= 2
        if t <= b and l <= r:
            # Liga a volta anterior ao início da seguinte sem abrir um atalho.
            append_cell((t, l - 1))

    for row, column in path:
        layout[row][column] = '.'

    # Liga a entrada exterior da espiral ao corredor original mais próximo.
    # O alvo é sempre uma célula aberta fora da área reservada, logo continua
    # ligado ao labirinto gerado originalmente.
    entrance_row, entrance_column = path[0]
    outside_open = [
        (row, column)
        for row in range(1, height - 1)
        for column in range(1, width - 1)
        if (row, column) not in reserved and layout[row][column] == '.'
    ]
    if not outside_open:
        raise ValueError("Não existe corredor original para ligar o Centro.")
    target_row, target_column = min(
        outside_open,
        key=lambda cell: abs(cell[0] - entrance_row) + abs(cell[1] - entrance_column),
    )
    connector = []
    row, column = entrance_row, entrance_column
    while column != target_column:
        column += 1 if target_column > column else -1
        connector.append((row, column))
    while row != target_row:
        row += 1 if target_row > row else -1
        connector.append((row, column))
    for cell_row, cell_column in connector:
        layout[cell_row][cell_column] = '.'
        reserved.add((cell_row, cell_column))

    altar_cell = path[-1]

    # A porta fica exactamente a meio da parede direita, no fim do labirinto.
    door_row = height // 2
    door_column = width - 1
    layout[door_row][door_column] = '.'
    altar_row, altar_column = altar_cell
    for column in range(altar_column, door_column + 1):
        layout[door_row][column] = '.'
    for row in range(min(altar_row, door_row), max(altar_row, door_row) + 1):
        layout[row][altar_column] = '.'

    reserved.add((door_row, door_column))
    reserved.update((door_row, column) for column in range(altar_column, door_column + 1))
    reserved.update((row, altar_column) for row in range(min(altar_row, door_row), max(altar_row, door_row) + 1))

    return {
        "cells": reserved,
        "spiral_path": path,
        "altar_cell": altar_cell,
        "door_cell": (door_row, door_column),
    }

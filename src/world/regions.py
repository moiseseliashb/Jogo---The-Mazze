"""Dados e validação das regiões que compõem o mundo de The Mazze.

Este módulo não define a geografia do jogo. Apenas descreve as regras que
cada região poderá declarar quando o mapa narrativo for definido.
"""
from dataclasses import dataclass
from typing import FrozenSet, Iterable, Optional, Tuple

Cell = Tuple[int, int]


@dataclass(frozen=True)
class WorldRegion:
    name: str
    cells: FrozenSet[Cell]
    region_type: str = "permanent"
    mutations_enabled: bool = False
    light_unlimited: bool = False
    energy_unlimited: bool = False

    def contains(self, cell: Cell) -> bool:
        return cell in self.cells


class RegionRegistry:
    """Regista regiões sem permitir sobreposição acidental de células."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self._regions = {}
        self._cell_to_region = {}

    def register(
        self,
        name: str,
        cells: Iterable[Cell],
        *,
        region_type: str = "permanent",
        mutations_enabled: bool = False,
        light_unlimited: bool = False,
        energy_unlimited: bool = False,
    ) -> WorldRegion:
        if not name or not name.strip():
            raise ValueError("O nome da região não pode estar vazio.")
        if name in self._regions:
            raise ValueError(f"A região '{name}' já está registada.")

        normalized = frozenset((int(row), int(column)) for row, column in cells)
        if not normalized:
            raise ValueError("Uma região precisa de pelo menos uma célula.")

        invalid = [cell for cell in normalized if not self._is_valid(cell)]
        if invalid:
            raise ValueError(f"A região '{name}' contém células fora do mapa: {invalid[:5]}")

        overlaps = [cell for cell in normalized if cell in self._cell_to_region]
        if overlaps:
            other_names = sorted({self._cell_to_region[cell] for cell in overlaps})
            raise ValueError(
                f"A região '{name}' sobrepõe-se a regiões existentes: {other_names}. "
                "A sobreposição precisa de ser definida explicitamente numa futura regra."
            )

        region = WorldRegion(
            name=name,
            cells=normalized,
            region_type=region_type,
            mutations_enabled=bool(mutations_enabled),
            light_unlimited=bool(light_unlimited),
            energy_unlimited=bool(energy_unlimited),
        )
        self._regions[name] = region
        for cell in normalized:
            self._cell_to_region[cell] = name
        return region

    def get_at(self, row: int, column: int) -> Optional[WorldRegion]:
        name = self._cell_to_region.get((row, column))
        return self._regions.get(name) if name else None

    def get(self, name: str) -> Optional[WorldRegion]:
        return self._regions.get(name)

    def unregister(self, name: str) -> bool:
        region = self._regions.pop(name, None)
        if region is None:
            return False
        for cell in region.cells:
            self._cell_to_region.pop(cell, None)
        return True

    def all(self):
        return tuple(self._regions.values())

    def _is_valid(self, cell: Cell) -> bool:
        row, column = cell
        return 0 <= row < self.height and 0 <= column < self.width

"""Inventário simples, preparado para a Caixa da Luz e o Artefato-Mãe."""


class Inventory:
    def __init__(self, capacity=8):
        if capacity < 1:
            raise ValueError("A capacidade do inventário deve ser positiva.")
        self.capacity = int(capacity)
        self._items = []

    @property
    def items(self):
        return tuple(self._items)

    def has(self, item_id):
        return any(item.get("id") == item_id for item in self._items)

    def add(self, item_id, *, name=None, metadata=None):
        if not item_id or not str(item_id).strip():
            raise ValueError("O item precisa de um identificador.")
        if self.has(item_id):
            return False
        if len(self._items) >= self.capacity:
            return False
        self._items.append({
            "id": str(item_id),
            "name": name or str(item_id),
            "metadata": dict(metadata or {}),
        })
        return True

    def remove(self, item_id):
        for index, item in enumerate(self._items):
            if item["id"] == item_id:
                return self._items.pop(index)
        return None

    def clear(self):
        self._items.clear()

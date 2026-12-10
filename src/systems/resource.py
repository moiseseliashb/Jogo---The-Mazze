"""Recurso genérico independente da reserva de luz do jogador."""


class Resource:
    def __init__(self, max_value=100.0, value=None):
        if max_value <= 0:
            raise ValueError("O valor máximo do recurso deve ser positivo.")
        self.max_value = float(max_value)
        self.value = self.max_value if value is None else self._clamp(value)

    def _clamp(self, value):
        return max(0.0, min(self.max_value, float(value)))

    @property
    def ratio(self):
        return self.value / self.max_value

    @property
    def depleted(self):
        return self.value <= 0.0

    def consume(self, amount):
        if amount < 0:
            raise ValueError("A quantidade a consumir não pode ser negativa.")
        previous = self.value
        self.value = self._clamp(self.value - amount)
        return previous - self.value

    def restore(self, amount):
        if amount < 0:
            raise ValueError("A quantidade a restaurar não pode ser negativa.")
        previous = self.value
        self.value = self._clamp(self.value + amount)
        return self.value - previous

    def refill(self):
        self.value = self.max_value

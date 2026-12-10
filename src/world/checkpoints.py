"""Pontos de salvamento em memória para a primeira versão."""


class CheckpointManager:
    def __init__(self):
        self._snapshot = None

    @property
    def has_checkpoint(self):
        return self._snapshot is not None

    def save(self, player, checkpoint_id=None):
        self._snapshot = {
            "id": checkpoint_id,
            "position": (float(player.position.x), float(player.position.y)),
            "light_energy": float(player.light.energy),
            "energy": float(player.energy.value) if hasattr(player, "energy") else None,
        }
        return dict(self._snapshot)

    def restore(self, player):
        if self._snapshot is None:
            return False
        x, y = self._snapshot["position"]
        player.position.update(x, y)
        player.light.energy = self._snapshot["light_energy"]
        if self._snapshot.get("energy") is not None and hasattr(player, "energy"):
            player.energy.value = self._snapshot["energy"]
        return True

    def describe(self):
        return dict(self._snapshot) if self._snapshot else None

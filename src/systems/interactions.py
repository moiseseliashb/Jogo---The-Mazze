"""Seleção de objetos interativos próximos do jogador."""


class InteractionSystem:
    def __init__(self, key_name="E"):
        self.key_name = key_name
        self.current_target = None

    def find_target(self, player_position, targets):
        nearest = None
        nearest_distance = float("inf")
        for target in targets:
            if getattr(target, "collected", False) or getattr(target, "carried", False):
                continue
            position = getattr(target, "position", None)
            radius = float(getattr(target, "interaction_radius", 0))
            if position is None or radius <= 0:
                continue
            distance = player_position.distance_to(position)
            if distance <= radius and distance < nearest_distance:
                nearest = target
                nearest_distance = distance
        self.current_target = nearest
        return nearest

    def interact(self, player, inventory):
        target = self.current_target
        if target is None:
            return False
        callback = getattr(target, "interact", None)
        if not callable(callback):
            return False
        return bool(callback(player, inventory))

    @property
    def prompt(self):
        if self.current_target is None:
            return None
        return getattr(self.current_target, "interaction_prompt", "Interagir [E]")

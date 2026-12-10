"""Caixa da Luz: recipiente único capaz de transportar o Artefacto-Mãe."""
import pygame


class LightBox:
    item_id = "light_box"
    item_name = "Caixa da Luz"
    interaction_radius = 52
    interaction_prompt = "Recolher Caixa da Luz [E]"

    def __init__(self, position):
        self.position = pygame.Vector2(position)
        self._spawn_position = self.position.copy()
        self.collected = False

    def interact(self, player, inventory):
        if self.collected or inventory.has(self.item_id):
            return False
        if not inventory.add(self.item_id, name=self.item_name):
            return False
        self.collected = True
        return True

    def reset_after_death(self):
        """A Caixa da Luz volta ao seu ponto aleatório original após a morte."""
        self.collected = False
        self.position.update(self._spawn_position)

    def draw(self, screen, camera_position):
        if self.collected:
            return
        point = self.position - camera_position
        center = (int(point.x), int(point.y))
        # Forma simples e legível; o acabamento visual final será refinado
        # quando a Zona da Luz e a sua direção artística forem integradas.
        pygame.draw.rect(screen, (105, 76, 39), (center[0] - 13, center[1] - 10, 26, 20), border_radius=4)
        pygame.draw.rect(screen, (220, 177, 91), (center[0] - 13, center[1] - 10, 26, 20), 2, border_radius=4)
        pygame.draw.line(screen, (255, 229, 157), (center[0] - 7, center[1]), (center[0] + 7, center[1]), 2)

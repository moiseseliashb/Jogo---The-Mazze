"""Altar no fim da estrutura em espiral do Centro."""
import pygame


class CenterAltar:
    interaction_radius = 62

    def __init__(self, position, restoration_system):
        self.position = pygame.Vector2(position)
        self.restoration_system = restoration_system

    @property
    def interaction_prompt(self):
        if self.restoration_system.restored:
            return "Artefacto-Mãe restaurado"
        return "Depositar Artefacto-Mãe [E]"

    def interact(self, player, inventory):
        return self.restoration_system.deposit_at_center(inventory)

    def draw(self, screen, camera_position):
        point = self.position - camera_position
        center = (int(point.x), int(point.y))
        pygame.draw.circle(screen, (35, 43, 56), center, 31)
        pygame.draw.circle(screen, (126, 105, 67), center, 27, 2)
        pygame.draw.circle(screen, (194, 157, 82), center, 18, 2)
        pygame.draw.circle(screen, (230, 205, 145), center, 7, 2)
        pygame.draw.circle(screen, (235, 218, 170), center, 3)

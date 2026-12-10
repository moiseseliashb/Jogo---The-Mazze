"""Porta final colocada a meio da parede direita do labirinto."""
import pygame


class ExitDoor:
    interaction_radius = 68

    def __init__(self, position, restoration_system):
        self.position = pygame.Vector2(position)
        self.restoration_system = restoration_system
        self.entered = False

    @property
    def interaction_prompt(self):
        if self.restoration_system.can_enter_exit():
            return "Entrar na porta [E]"
        return "A porta está selada"

    def interact(self, player, inventory):
        if not self.restoration_system.can_enter_exit():
            return False
        self.entered = True
        return True

    def draw(self, screen, camera_position):
        point = self.position - camera_position
        rect = pygame.Rect(int(point.x - 19), int(point.y - 30), 38, 60)
        if self.restoration_system.can_enter_exit():
            fill, edge = (82, 111, 123), (224, 190, 112)
        else:
            fill, edge = (25, 31, 43), (92, 105, 120)
        pygame.draw.rect(screen, fill, rect, border_radius=8)
        pygame.draw.rect(screen, edge, rect, 3, border_radius=8)
        pygame.draw.circle(screen, (239, 211, 151), (rect.right - 8, rect.centery), 3)

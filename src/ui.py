"""HUD minimalista de The Mazze 1, ancorado à margem inferior."""
import pygame


class GameHUD:
    def __init__(self):
        self.title_font = pygame.font.Font(None, 22)
        self.value_font = pygame.font.Font(None, 20)

    def draw(self, screen, light, interaction_prompt=None, death_message=None):
        # O painel acompanha a altura da janela, inclusive em fullscreen.
        panel_width = 246
        panel_height = 66
        margin = 18
        panel_x = margin
        panel_y = screen.get_height() - panel_height - margin

        panel = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        panel.fill((7, 12, 22, 205))
        pygame.draw.rect(
            panel, (67, 91, 117, 220), panel.get_rect(), 1, border_radius=8
        )
        screen.blit(panel, (panel_x, panel_y))

        label = self.title_font.render("LUZ", True, (177, 220, 245))
        screen.blit(label, (panel_x + 12, panel_y + 8))

        ratio = max(0.0, min(1.0, light.energy / max(1.0, light.max_energy)))
        bar_rect = pygame.Rect(panel_x + 12, panel_y + 36, 164, 12)
        pygame.draw.rect(screen, (27, 37, 51), bar_rect, border_radius=5)

        fill_rect = pygame.Rect(
            bar_rect.x, bar_rect.y, int(bar_rect.width * ratio), bar_rect.height
        )
        if fill_rect.width:
            color = (102, 204, 244) if ratio > 0.3 else (224, 111, 86)
            pygame.draw.rect(screen, color, fill_rect, border_radius=5)

        value = self.value_font.render(
            f"{int(light.energy):03d}%", True, (225, 239, 249)
        )
        screen.blit(value, (panel_x + 184, panel_y + 33))

        if death_message:
            message = self.title_font.render(death_message, True, (255, 205, 175))
            message_rect = message.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
            screen.blit(message, message_rect)

        if interaction_prompt and not death_message:
            prompt = self.value_font.render(interaction_prompt, True, (225, 239, 249))
            prompt_rect = prompt.get_rect(center=(screen.get_width() // 2, screen.get_height() - 34))
            screen.blit(prompt, prompt_rect)

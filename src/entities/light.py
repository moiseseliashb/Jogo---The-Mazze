import pygame
import math

from config.lighting_config import (
    LIGHT_RAY_COUNT,
    LIGHT_BASE_RADIUS,
    LIGHT_PULSE_AMOUNT,
    LIGHT_PULSE_SPEED
)


class Light:

    def __init__(
        self,
        max_energy,
        idle_consumption,
        moving_consumption
    ):

        self.max_energy = max_energy
        self.energy = max_energy

        self.idle_consumption = idle_consumption
        self.moving_consumption = moving_consumption

        self.ray_count = LIGHT_RAY_COUNT

        # --- Dados para o efeito pulsação

        self.base_radius = LIGHT_BASE_RADIUS
        self.pulse_amount = LIGHT_PULSE_AMOUNT
        self.pulse_speed = LIGHT_PULSE_SPEED

        self.time = 0.0
        self.current_radius = self.base_radius
        self.intensity_ratio = 1.0

    def update(self, dt, is_moving, consumption_enabled=True):

        self.time += dt

        pulse = math.sin(
            self.time * self.pulse_speed
        )

        # A intensidade visual acompanha a reserva apresentada no HUD.
        # Menos Luz significa menor alcance, não apenas uma barra mais vazia.
        self.intensity_ratio = max(
            0.0,
            min(1.0, self.energy / max(1.0, self.max_energy))
        )
        pulsing_radius = self.base_radius + pulse * self.pulse_amount
        self.current_radius = max(0.0, pulsing_radius * self.intensity_ratio)

        if is_moving:
            consumption = self.moving_consumption
        else:
            consumption = self.idle_consumption

        if consumption_enabled:
            self.energy -= consumption * dt

        self.energy = max(0, self.energy)
        self.intensity_ratio = max(
            0.0,
            min(1.0, self.energy / max(1.0, self.max_energy))
        )
        self.current_radius = max(0.0, pulsing_radius * self.intensity_ratio)

    def calculate_visibility(
        self,
        position,
        maze
    ):

        points = []

        angle_step = (
            math.tau / self.ray_count
        )

        for ray_index in range(
            self.ray_count
        ):

            angle = ray_index * angle_step

            direction = pygame.Vector2(
                math.cos(angle),
                math.sin(angle)
            )

            ray_end = (
                position
                +
                direction * self.current_radius
            )

            visible_point = maze.raycast(
                position,
                ray_end
            )

            points.append(
                self.get_light_data(
                    position,
                    visible_point
                )
            )

        return points

    def get_intensity(self, distance):

        if distance >= self.current_radius:
            return 0

        intensity = (
            1
            -
            distance / self.current_radius
        )

        return intensity

    def get_intensity_at(
        self,
        light_position,
        target_position
    ):

        distance = light_position.distance_to(
            target_position
        )

        return self.get_intensity(
            distance
        )

    def apply_to_color(
        self,
        color,
        intensity
    ):

        r, g, b = color

        return (
            int(r * intensity),
            int(g * intensity),
            int(b * intensity)
        )

    def get_light_data(
        self,
        light_position,
        target_position
    ):

        intensity = self.get_intensity_at(
            light_position,
            target_position
        )

        return {
            'position': target_position,
            'intensity': intensity
        }
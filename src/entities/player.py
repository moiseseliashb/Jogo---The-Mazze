import pygame
from entities.light import Light
from systems.resource import Resource

from config.player_config import (
    PLAYER_RADIUS,
    PLAYER_SPEED,
    PLAYER_LIGHT_MAX_ENERGY,
    PLAYER_LIGHT_IDLE_CONSUMPTION,
    PLAYER_LIGHT_MOVING_CONSUMPTION
)

class Player:
    def __init__ (self, position):

        self.position = pygame.Vector2(position)
        self.radius = PLAYER_RADIUS
        self.speed = PLAYER_SPEED
        # Energia é um recurso separado da luz; a sua função será definida
        # quando as mecânicas próprias desse recurso forem especificadas.
        self.energy = Resource(max_value=100)

        self.light_consumption_enabled = True

        self.light = Light(
            max_energy=PLAYER_LIGHT_MAX_ENERGY,
            idle_consumption=PLAYER_LIGHT_IDLE_CONSUMPTION,
            moving_consumption=PLAYER_LIGHT_MOVING_CONSUMPTION)
    

    def update(self, dt, maze, region_registry=None):
        direction = pygame.Vector2(0, 0)

        keys = pygame.key.get_pressed()

        # -------- Luz do jogador -    
        

        if keys[pygame.K_a]:
            direction.x -= 1
        
        if keys[pygame.K_s]:
            direction.y -= 1
        
        if keys[pygame.K_z]:
            direction.y += 1
        
        if keys[pygame.K_x]:
            direction.x += 1

        
        is_moving = direction.length_squared() > 0

        # Regiões ainda não são colocadas no mapa nesta fase. Quando forem
        # definidas, as suas propriedades passam a controlar os recursos.
        light_unlimited = False
        if region_registry is not None:
            cell_size = maze.cell_size
            row = int(self.position.y // cell_size)
            column = int(self.position.x // cell_size)
            region = region_registry.get_at(row, column)
            light_unlimited = bool(region and region.light_unlimited)

        self.light.update(
            dt,
            is_moving,
            consumption_enabled=self.light_consumption_enabled and not light_unlimited,
        )

        
        
        # ... Estabilizador de velocidade diagonal
        if direction.length_squared() > 0:
            direction = direction.normalize()
        
        movement = direction * self.speed * dt

        new_position = self.position.copy()
        new_position.x += movement.x

        if not maze.collides_with_circle(new_position, self.radius):

            self.position.x = new_position.x

        
        new_position = self.position.copy()
        new_position.y += movement.y

        if not maze.collides_with_circle(new_position, self.radius):

            self.position.y = new_position.y

        # .... 
    
    def draw(self, screen, camera_position):
        screen_position = self.position - camera_position

        # O tamanho e a aparência do jogador são constantes.
        # É a luz ambiente/lanterna à sua volta (LightingRenderer), e não
        # o corpo do jogador, que perde alcance quando a reserva diminui.
        player_color = (164, 224, 255)
        pygame.draw.circle(
            screen,
            player_color,
            (int(screen_position.x), int(screen_position.y)),
            self.radius
        )

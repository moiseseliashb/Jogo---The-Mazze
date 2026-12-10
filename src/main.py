import pygame

from config.game_config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    GAME_TITLE
)

from config.maze_config import (
    MAZE_WIDTH,
    MAZE_HEIGHT,
    CELL_SIZE,
    MAZE_MUTATION_INTERVAL,
    MAZE_MUTATION_SIZE,
    MAZE_PLAYER_SAFE_RADIUS,
    MAZE_MUTATION_INFLUENCE_RADIUS,
    MAZE_MIN_REACHABLE_RATIO
)

from entities.player import Player
from camera import Camera
from maze.maze import Maze
from maze.maze_generate import generate_maze, set_cell_size
from maze.maze_mutation import MazeMutation
from lighting.lighting_renderer import LightingRenderer
from entities.artifact import MotherArtifact
from entities.light_box import LightBox
from entities.center_altar import CenterAltar
from entities.exit_door import ExitDoor
from world.center_layout import build_spiral_center
from maze.pathfinding import PathFinding
import random
from systems.inventory import Inventory
from systems.interactions import InteractionSystem
from systems.artifact_restoration import ArtifactRestoration
from world.checkpoints import CheckpointManager
from systems.death import DeathSystem
from systems.quest_recovery import QuestItemRecovery
from ui import GameHUD


pygame.init()


# --------------------------------------------------
# LABIRINTO
# --------------------------------------------------

maze_layout = [list(row) for row in generate_maze(MAZE_WIDTH, MAZE_HEIGHT)]
center_layout = build_spiral_center(maze_layout)
maze = Maze(
    maze_layout,
    CELL_SIZE
)
maze.register_region(
    "Centro", center_layout["cells"], mutations_enabled=False,
    region_type="permanent"
)


# --------------------------------------------------
# CONFIGURAÇÃO DA JANELA
# --------------------------------------------------

WIDTH = WINDOW_WIDTH
HEIGHT = WINDOW_HEIGHT

fullscreen = False

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

pygame.display.set_caption(GAME_TITLE)


# --------------------------------------------------
# MUNDO
# --------------------------------------------------

WORLD_WIDTH = maze.width * maze.cell_size
WORLD_HEIGHT = maze.height * maze.cell_size


# --------------------------------------------------
# PLAYER
# --------------------------------------------------

spawn_row = 1
spawn_column = 1

player_position = pygame.Vector2(
    spawn_column * maze.cell_size
    + maze.cell_size / 2,

    spawn_row * maze.cell_size
    + maze.cell_size / 2
)

player = Player(player_position)
inventory = Inventory(capacity=8)
interaction_system = InteractionSystem(key_name="E")
restoration_system = ArtifactRestoration()  # O altar e a porta usam a estrutura terminal em espiral.
checkpoint_manager = CheckpointManager()
# O ponto inicial funciona como primeiro ponto de salvamento.
checkpoint_manager.save(player, checkpoint_id="initial_spawn")
death_system = DeathSystem(respawn_delay=1.25)
quest_item_recovery = QuestItemRecovery()


# --------------------------------------------------
# ARTEFACTO-MÃE E CAIXA DA LUZ
# --------------------------------------------------

artifact = MotherArtifact(maze)
artifact.reserved_cells = set(center_layout["cells"])
artifact.relocate(player.position)

center_row, center_column = center_layout["altar_cell"]
center_altar = CenterAltar(
    pygame.Vector2(
        center_column * maze.cell_size + maze.cell_size / 2,
        center_row * maze.cell_size + maze.cell_size / 2,
    ),
    restoration_system,
)
door_row, door_column = center_layout["door_cell"]
exit_door = ExitDoor(
    pygame.Vector2(
        door_column * maze.cell_size + maze.cell_size / 2,
        door_row * maze.cell_size + maze.cell_size / 2,
    ),
    restoration_system,
)


def find_random_open_area(maze, origin, excluded_cells=(), min_distance=5):
    """Escolhe uma praça 3x3 alcançável, sem inventar coordenadas de zonas."""
    pathfinder = PathFinding(maze)
    origin_cell = pathfinder.world_to_cell(origin)
    reachable = pathfinder.get_reachable_cells(origin_cell)
    excluded = set(excluded_cells)

    candidates = [
        cell for cell, distance in reachable.items()
        if cell not in excluded
        and distance >= min_distance
        and artifact.is_open_area(cell)
        and all((cell[0] + dr, cell[1] + dc) not in excluded
                for dr in (-1, 0, 1) for dc in (-1, 0, 1))
    ]
    if not candidates:
        # Segunda tentativa: continua a exigir uma área aberta e alcançável,
        # mas permite uma distância menor em mapas compactos.
        candidates = [
            cell for cell in reachable
            if cell not in excluded
            and artifact.is_open_area(cell)
            and all((cell[0] + dr, cell[1] + dc) not in excluded
                    for dr in (-1, 0, 1) for dc in (-1, 0, 1))
        ]
    if not candidates:
        return None
    return random.choice(candidates)


light_box_cell = find_random_open_area(
    maze,
    player.position,
    excluded_cells=set(center_layout["cells"]) | {artifact.cell},
    min_distance=5,
)

light_box = None
if light_box_cell is not None:
    box_row, box_column = light_box_cell
    light_box_position = pygame.Vector2(
        box_column * maze.cell_size + maze.cell_size / 2,
        box_row * maze.cell_size + maze.cell_size / 2,
    )
    light_box = LightBox(light_box_position)

interactive_objects = [artifact, center_altar, exit_door]
if light_box is not None:
    interactive_objects.append(light_box)


# --------------------------------------------------
# MUTAÇÃO
# --------------------------------------------------

maze_mutation = MazeMutation(
    maze,
    mutation_interval=MAZE_MUTATION_INTERVAL,
    mutation_size=MAZE_MUTATION_SIZE,
    player_safe_radius=MAZE_PLAYER_SAFE_RADIUS,
    mutation_influence_radius=MAZE_MUTATION_INFLUENCE_RADIUS,
    min_reachable_ratio=MAZE_MIN_REACHABLE_RATIO
)


# --------------------------------------------------
# CÂMERA
# --------------------------------------------------

SCREEN_WIDTH, SCREEN_HEIGHT = screen.get_size()

camera = Camera(
    SCREEN_WIDTH,
    SCREEN_HEIGHT
)


# --------------------------------------------------
# ILUMINAÇÃO
# --------------------------------------------------

lighting_renderer = LightingRenderer(
    screen,
    maze,
    camera
)

hud = GameHUD()


# --------------------------------------------------
# ALTERAR MODO DE TELA
# --------------------------------------------------

def set_display_mode(fullscreen_mode):

    global screen
    global fullscreen
    global WIDTH
    global HEIGHT

    fullscreen = fullscreen_mode

    if fullscreen:

        screen = pygame.display.set_mode(
            (0, 0),
            pygame.FULLSCREEN
        )

    else:

        screen = pygame.display.set_mode(
            (
                WIDTH,
                HEIGHT
            )
        )

    SCREEN_WIDTH, SCREEN_HEIGHT = screen.get_size()

    # Atualiza a câmera.

    camera.viewport_width = SCREEN_WIDTH
    camera.viewport_height = SCREEN_HEIGHT

    # Atualiza as superfícies da iluminação.

    lighting_renderer.update_screen(
        screen
    )


# --------------------------------------------------
# CLOCK
# --------------------------------------------------

clock = pygame.time.Clock()

print("Starting the game...")


# --------------------------------------------------
# GAME LOOP
# --------------------------------------------------

running = True

while running:

    # --------------------------------------------------
    # EVENTOS
    # --------------------------------------------------

    for event in pygame.event.get():

        # Fechar janela
        if event.type == pygame.QUIT:

            running = False


        # --------------------------------------------------
        # Redimensionamento da janela
        # --------------------------------------------------

        elif event.type == pygame.VIDEORESIZE:

            if not fullscreen:

                SCREEN_WIDTH = event.w
                SCREEN_HEIGHT = event.h

                screen = pygame.display.set_mode(
                    (
                        SCREEN_WIDTH,
                        SCREEN_HEIGHT
                    )
                )

                camera.viewport_width = SCREEN_WIDTH
                camera.viewport_height = SCREEN_HEIGHT

                lighting_renderer.update_screen(
                    screen
                )


        # --------------------------------------------------
        # Teclas
        # --------------------------------------------------

        elif event.type == pygame.KEYDOWN:

            # ------------------------------------------
            # F11
            # ------------------------------------------

            if event.key == pygame.K_F11:

                set_display_mode(
                    not fullscreen
                )


            # ------------------------------------------
            # INTERAÇÃO [E]
            # Artefacto, Caixa da Luz, altar em espiral e porta final.
            # ------------------------------------------

            elif event.key == pygame.K_e and not death_system.is_dead:
                interaction_system.interact(player, inventory)
                if exit_door.entered:
                    running = False

            # ------------------------------------------
            # ESC
            # ------------------------------------------

            elif event.key == pygame.K_ESCAPE:

                if fullscreen:

                    set_display_mode(
                        False
                    )

                else:

                    running = False


    # --------------------------------------------------
    # DELTA TIME
    # --------------------------------------------------

    dt = clock.tick(FPS) / 1000


    # --------------------------------------------------
    # ESTADO APÓS RESTAURAÇÃO DO ARTEFACTO-MÃE
    # --------------------------------------------------

    if restoration_system.restored:
        maze_mutation.disable()
        player.light.energy = player.light.max_energy
        player.light_consumption_enabled = False

    # --------------------------------------------------
    # PLAYER
    # --------------------------------------------------

    if not death_system.is_dead:
        player.update(
            dt,
            maze,
            maze.region_registry
        )

    # Luz a zero inicia a morte; após uma breve pausa, o jogador regressa
    # ao último checkpoint com os recursos guardados nesse ponto.
    restored_after_death = death_system.update(dt, player, checkpoint_manager)
    if restored_after_death:
        # A morte faz perder os dois objectos essenciais da missão.
        quest_item_recovery.recover_after_death(
            inventory, artifact, light_box, player.position
        )


    # --------------------------------------------------
    # INTERAÇÕES PRÓXIMAS
    # --------------------------------------------------

    artifact.set_inventory_context(inventory)
    interaction_system.find_target(player.position, interactive_objects)


    # --------------------------------------------------
    # ARTEFATO
    # --------------------------------------------------

    artifact.update(
        dt,
        player.position
    )


    # --------------------------------------------------
    # DISTÂNCIA ATÉ O ARTEFATO
    # --------------------------------------------------

    artifact_distance = artifact.get_distance_to_player(
        player.position
    )


    # --------------------------------------------------
    # MUTAÇÃO
    # --------------------------------------------------

    maze_mutation.update(
        dt,
        player.position,
        artifact_distance,
        artifact.cell
    )


    # --------------------------------------------------
    # LIMITES DO PLAYER
    # --------------------------------------------------

    player.position.x = max(
        player.radius,
        min(
            WORLD_WIDTH - player.radius,
            player.position.x
        )
    )

    player.position.y = max(
        player.radius,
        min(
            WORLD_HEIGHT - player.radius,
            player.position.y
        )
    )


    # --------------------------------------------------
    # CÂMERA
    # --------------------------------------------------

    camera.update(
        player.position,
        WORLD_WIDTH,
        WORLD_HEIGHT
    )


    # --------------------------------------------------
    # RENDER
    # --------------------------------------------------

    screen.fill(
        (0, 0, 0)
    )


    maze.draw(
        screen,
        camera.position
    )

    artifact.draw(
        screen,
        camera.position
    )

    if light_box is not None:
        light_box.draw(screen, camera.position)

    center_altar.draw(screen, camera.position)
    exit_door.draw(screen, camera.position)

    player.draw(
        screen,
        camera.position
    )


    lighting_renderer.render(
        player.light,
        player.position
    )

    hud.draw(screen, player.light, interaction_system.prompt, death_system.message)

    # Escurecimento gradual por cima de toda a cena durante morte/renascimento.
    if death_system.overlay_alpha > 0:
        fade_overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        fade_overlay.fill((0, 0, 0, death_system.overlay_alpha))
        screen.blit(fade_overlay, (0, 0))


    # --------------------------------------------------
    # DISPLAY
    # --------------------------------------------------

    pygame.display.flip()


pygame.quit()
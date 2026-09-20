import pygame

from entities.player import Player
from camera import Camera
from maze.maze import Maze
from maze.mazes import generate_maze, set_cell_size
from maze.maze_mutation import MazeMutation
from lighting.lighting_renderer import LightingRenderer


pygame.init()


# --------------------------------------------------
# LABIRINTO
# --------------------------------------------------

maze = Maze(
    generate_maze(51, 51),
    set_cell_size()
)


# --------------------------------------------------
# MUTAÇÃO
# --------------------------------------------------

mutation = MazeMutation(
    maze,
    mutation_interval=3.0,
    player_safe_radius=150,
    mutation_influence_radius=500,
    min_reachable_ratio=0.85
)


# --------------------------------------------------
# CONFIGURAÇÃO DA JANELA
# --------------------------------------------------

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

fullscreen = False

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

pygame.display.set_caption("The Mazze")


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


# --------------------------------------------------
# CÂMERA
# --------------------------------------------------

WIDTH, HEIGHT = screen.get_size()

camera = Camera(
    WIDTH,
    HEIGHT
)


# --------------------------------------------------
# ILUMINAÇÃO
# --------------------------------------------------

lighting_renderer = LightingRenderer(
    screen,
    maze,
    camera
)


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
                WINDOW_WIDTH,
                WINDOW_HEIGHT
            )
        )

    WIDTH, HEIGHT = screen.get_size()

    # Atualiza a câmera.

    camera.viewport_width = WIDTH
    camera.viewport_height = HEIGHT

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


        # Redimensionamento da janela
        elif event.type == pygame.VIDEORESIZE:

            if not fullscreen:

                WIDTH = event.w
                HEIGHT = event.h

                screen = pygame.display.set_mode(
                    (WIDTH, HEIGHT),
                    pygame.RESIZABLE
                )

                camera.viewport_width = WIDTH
                camera.viewport_height = HEIGHT

                lighting_renderer.update_screen(
                    screen
                )


        # Teclas
        elif event.type == pygame.KEYDOWN:

            # ------------------------------------------
            # F11
            # ------------------------------------------

            if event.key == pygame.K_F11:

                set_display_mode(
                    not fullscreen
                )


            # ------------------------------------------
            # ESC
            # ------------------------------------------

            elif event.key == pygame.K_ESCAPE:

                if fullscreen:

                    # Sai do fullscreen,
                    # mas mantém o jogo aberto.

                    set_display_mode(
                        False
                    )

                else:

                    # Na janela normal,
                    # ESC encerra o jogo.

                    running = False


            # ------------------------------------------
            # TESTE MANUAL DE MUTAÇÃO
            # ------------------------------------------

            elif event.key == pygame.K_m:

                mutation.mutate()


    # --------------------------------------------------
    # DELTA TIME
    # --------------------------------------------------

    dt = clock.tick(60) / 1000


    # --------------------------------------------------
    # PLAYER
    # --------------------------------------------------

    player.update(
        dt,
        maze
    )


    # --------------------------------------------------
    # MUTAÇÃO
    # --------------------------------------------------

    mutation.update(
        dt,
        player.position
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


    player.draw(
        screen,
        camera.position
    )


    lighting_renderer.render(
        player.light,
        player.position
    )


    # --------------------------------------------------
    # DISPLAY
    # --------------------------------------------------

    pygame.display.flip()


pygame.quit()
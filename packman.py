import pygame
import math
import random

pygame.init()

# --- Fenêtre ---
WIDTH, HEIGHT = 800, 600
TILE = 24
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pac-Man Neo")

clock = pygame.time.Clock()

# --- Couleurs ---
BLACK = (5, 5, 10)
NEON_BLUE = (0, 200, 255)
YELLOW = (255, 255, 0)
RED = (255, 60, 80)
PINK = (255, 105, 180)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
WHITE = (255, 255, 255)

# --- Police ---
font_big = pygame.font.Font(None, 90)
font_med = pygame.font.Font(None, 50)
font_small = pygame.font.Font(None, 30)

# --- Labyrinthe (1 = mur, 0 = vide) ---
maze_layout = [
    "11111111111111111111",
    "10000000001100000001",
    "10111111001101111101",
    "10100001000001000101",
    "10101101011101010101",
    "10001100010001000101",
    "11101111011101110111",
    "10000000000000000001",
    "10111101111101111101",
    "10000100010001000001",
    "11110111011101110111",
    "10000100000001000001",
    "10111101111101111101",
    "10000000000000000001",
    "11111111111111111111",
]

ROWS = len(maze_layout)
COLS = len(maze_layout[0])

# Centrage du labyrinthe
offset_x = (WIDTH - COLS * TILE) // 2
offset_y = (HEIGHT - ROWS * TILE) // 2

walls = []
pellets = []
empty_cells = []

for row in range(ROWS):
    for col in range(COLS):
        char = maze_layout[row][col]
        x = col * TILE + offset_x
        y = row * TILE + offset_y
        rect = pygame.Rect(x, y, TILE, TILE)
        if char == "1":
            walls.append(rect)
        else:
            # case vide
            empty_cells.append((row, col))
            # pastille au centre
            pellets.append((x + TILE // 2, y + TILE // 2))

# --- Fonctions utilitaires ---

def cell_to_pos(row, col):
    x = col * TILE + offset_x + TILE // 2
    y = row * TILE + offset_y + TILE // 2
    return x, y

def draw_neon_maze(surface):
    for wall in walls:
        pygame.draw.rect(surface, NEON_BLUE, wall, 2)
        pygame.draw.rect(surface, (0, 40, 80), wall.inflate(-8, -8))

def draw_pacman(surface, x, y, direction, mouth_angle):
    radius = 10
    angles = {
        "right": 0,
        "down": math.pi / 2,
        "left": math.pi,
        "up": -math.pi / 2
    }
    rot = angles[direction]
    start_angle = rot + mouth_angle
    end_angle = rot - mouth_angle

    pygame.draw.circle(surface, YELLOW, (int(x), int(y)), radius)
    pygame.draw.polygon(surface, BLACK, [
        (x, y),
        (x + radius * math.cos(start_angle), y + radius * math.sin(start_angle)),
        (x + radius * math.cos(end_angle), y + radius * math.sin(end_angle))
    ])

def draw_ghost(surface, x, y, color):
    body_rect = pygame.Rect(int(x) - 10, int(y) - 10, 20, 20)
    pygame.draw.rect(surface, color, body_rect, border_radius=10)
    pygame.draw.circle(surface, color, (int(x), int(y) - 10), 10)

    pygame.draw.circle(surface, WHITE, (int(x) - 4, int(y) - 10), 3)
    pygame.draw.circle(surface, WHITE, (int(x) + 4, int(y) - 10), 3)
    pygame.draw.circle(surface, BLACK, (int(x) - 4, int(y) - 10), 1)
    pygame.draw.circle(surface, BLACK, (int(x) + 4, int(y) - 10), 1)

def dir_to_vec(direction):
    if direction == "left":
        return -1, 0
    if direction == "right":
        return 1, 0
    if direction == "up":
        return 0, -1
    if direction == "down":
        return 0, 1
    return 0, 0

def move_with_collision(x, y, dx, dy, speed):
    new_x = x + dx * speed
    new_y = y + dy * speed
    rect = pygame.Rect(new_x - 9, new_y - 9, 18, 18)
    for wall in walls:
        if rect.colliderect(wall):
            return x, y
    return new_x, new_y

# --- États ---
STATE_MENU = 0
STATE_GAME = 1
STATE_GAME_OVER = 2
state = STATE_MENU

score = 0

# --- Pac-Man & Fantômes (variables globales pour reset) ---
pacman_x = pacman_y = 0
pacman_speed = 2.5
direction = "left"
mouth_angle = 0.0
mouth_opening = True

ghosts = []
ghost_colors = [RED, PINK, CYAN, ORANGE]

def reset_game():
    global pacman_x, pacman_y, direction, mouth_angle, mouth_opening, pellets, ghosts, score

    score = 0
    direction = "left"
    mouth_angle = 0.0
    mouth_opening = True

    # Pac-Man spawn sur une vraie case vide (par ex. proche du centre)
    center_cell = empty_cells[len(empty_cells) // 2]
    pacman_x, pacman_y = cell_to_pos(*center_cell)

    # Reset pellets
    pellets = []
    for row in range(ROWS):
        for col in range(COLS):
            if maze_layout[row][col] == "0":
                x = col * TILE + offset_x + TILE // 2
                y = row * TILE + offset_y + TILE // 2
                pellets.append((x, y))

    # Fantômes : spawn sur d'autres cases vides
    ghosts = []
    random_cells = random.sample(empty_cells, 4)
    for i in range(4):
        gx, gy = cell_to_pos(*random_cells[i])
        ghosts.append({
            "x": gx,
            "y": gy,
            "speed": 2,
            "dir": random.choice(["left", "right", "up", "down"]),
            "color": ghost_colors[i]
        })

def ghost_random_direction(ghost):
    dirs = ["left", "right", "up", "down"]
    ghost["dir"] = random.choice(dirs)

# --- Menu animation ---
title_pulse = 0

reset_game()

run = True
while run:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if state == STATE_MENU:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                reset_game()
                state = STATE_GAME

        elif state == STATE_GAME:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    direction = "left"
                elif event.key == pygame.K_RIGHT:
                    direction = "right"
                elif event.key == pygame.K_UP:
                    direction = "up"
                elif event.key == pygame.K_DOWN:
                    direction = "down"

        elif state == STATE_GAME_OVER:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                state = STATE_MENU

    screen.fill(BLACK)

    if state == STATE_MENU:
        title_pulse += 0.08
        scale = 1 + 0.05 * math.sin(title_pulse)

        title_text = font_big.render("PAC-MAN NEO", True, NEON_BLUE)
        tw, th = title_text.get_size()
        title_surf = pygame.transform.smoothscale(title_text, (int(tw * scale), int(th * scale)))
        screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 120))

        sub_text = font_med.render("Appuie sur ENTREE pour jouer", True, WHITE)
        screen.blit(sub_text, (WIDTH // 2 - sub_text.get_width() // 2, 300))

        hint_text = font_small.render("Flèches pour bouger, évite les fantômes", True, (150, 150, 150))
        screen.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, 350))

    elif state == STATE_GAME:
        # Déplacement Pac-Man
        dx, dy = dir_to_vec(direction)
        pacman_x, pacman_y = move_with_collision(pacman_x, pacman_y, dx, dy, pacman_speed)

        # Animation bouche
        if mouth_opening:
            mouth_angle += 0.08
            if mouth_angle >= 0.6:
                mouth_opening = False
        else:
            mouth_angle -= 0.08
            if mouth_angle <= 0.1:
                mouth_opening = True

        # Déplacement fantômes
        for ghost in ghosts:
            gdx, gdy = dir_to_vec(ghost["dir"])
            old_x, old_y = ghost["x"], ghost["y"]
            ghost["x"], ghost["y"] = move_with_collision(ghost["x"], ghost["y"], gdx, gdy, ghost["speed"])
            if int(old_x) == int(ghost["x"]) and int(old_y) == int(ghost["y"]):
                ghost_random_direction(ghost)
            if random.random() < 0.01:
                ghost_random_direction(ghost)

        # Manger pastilles
        pac_rect = pygame.Rect(pacman_x - 8, pacman_y - 8, 16, 16)
        new_pellets = []
        for px, py in pellets:
            if pac_rect.collidepoint(px, py):
                score += 10
            else:
                new_pellets.append((px, py))
        pellets = new_pellets

        # Collision fantômes
        for ghost in ghosts:
            ghost_rect = pygame.Rect(ghost["x"] - 9, ghost["y"] - 9, 18, 18)
            if pac_rect.colliderect(ghost_rect):
                state = STATE_GAME_OVER

        # Dessin
        draw_neon_maze(screen)

        for px, py in pellets:
            pygame.draw.circle(screen, (230, 230, 230), (px, py), 3)

        draw_pacman(screen, pacman_x, pacman_y, direction, mouth_angle)

        for ghost in ghosts:
            draw_ghost(screen, ghost["x"], ghost["y"], ghost["color"])

        score_text = font_small.render(f"Score : {score}", True, WHITE)
        screen.blit(score_text, (20, 20))

    elif state == STATE_GAME_OVER:
        over_text = font_big.render("GAME OVER", True, RED)
        screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, 200))

        score_text = font_med.render(f"Score : {score}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 300))

        info_text = font_small.render("ENTREE : retour au menu", True, (180, 180, 180))
        screen.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, 360))

    pygame.display.flip()

pygame.quit()
"""
2D Space Shooter Game
----------------------
A simple arcade-style space shooter built with Pygame.
Uses colored shapes (no external image assets required).

Controls:
    LEFT / RIGHT arrow keys -> move the player ship
    SPACE                   -> shoot bullets
    R                       -> restart after Game Over
"""

import pygame
import random
import sys

# ----------------------------------------------------------------------
# INITIALIZATION
# ----------------------------------------------------------------------
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 700
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("2D Space Shooter")

clock = pygame.time.Clock()
FPS = 60

# ----------------------------------------------------------------------
# COLORS
# ----------------------------------------------------------------------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 220, 90)
RED = (220, 50, 50)
YELLOW = (255, 220, 0)
GRAY = (120, 120, 120)

# ----------------------------------------------------------------------
# FONTS
# ----------------------------------------------------------------------
font_small = pygame.font.SysFont("arial", 24)
font_large = pygame.font.SysFont("arial", 48, bold=True)

# ----------------------------------------------------------------------
# GAME SETTINGS
# ----------------------------------------------------------------------
PLAYER_WIDTH, PLAYER_HEIGHT = 50, 40
PLAYER_SPEED = 7

BULLET_WIDTH, BULLET_HEIGHT = 5, 15
BULLET_SPEED = 9

ENEMY_WIDTH, ENEMY_HEIGHT = 40, 30
ENEMY_SPAWN_RATE = 45          # lower = more frequent spawns (in frames)
ENEMY_MIN_SPEED = 2
ENEMY_MAX_SPEED = 5


# ----------------------------------------------------------------------
# PLAYER CLASS
# ----------------------------------------------------------------------
class Player:
    def __init__(self):
        self.rect = pygame.Rect(
            SCREEN_WIDTH // 2 - PLAYER_WIDTH // 2,
            SCREEN_HEIGHT - PLAYER_HEIGHT - 20,
            PLAYER_WIDTH,
            PLAYER_HEIGHT,
        )
        self.speed = PLAYER_SPEED

    def move(self, keys):
        # Move left/right within screen bounds
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed

    def draw(self, surface):
        # Draw ship as a simple triangle (nose pointing up)
        tip = (self.rect.centerx, self.rect.top)
        left = (self.rect.left, self.rect.bottom)
        right = (self.rect.right, self.rect.bottom)
        pygame.draw.polygon(surface, GREEN, [tip, left, right])


# ----------------------------------------------------------------------
# BULLET CLASS
# ----------------------------------------------------------------------
class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(
            x - BULLET_WIDTH // 2, y, BULLET_WIDTH, BULLET_HEIGHT
        )
        self.speed = BULLET_SPEED

    def update(self):
        self.rect.y -= self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, YELLOW, self.rect)

    def is_off_screen(self):
        return self.rect.bottom < 0


# ----------------------------------------------------------------------
# ENEMY CLASS
# ----------------------------------------------------------------------
class Enemy:
    def __init__(self):
        x = random.randint(0, SCREEN_WIDTH - ENEMY_WIDTH)
        self.rect = pygame.Rect(x, -ENEMY_HEIGHT, ENEMY_WIDTH, ENEMY_HEIGHT)
        self.speed = random.randint(ENEMY_MIN_SPEED, ENEMY_MAX_SPEED)

    def update(self):
        self.rect.y += self.speed

    def draw(self, surface):
        # Draw enemy as a downward-pointing triangle
        tip = (self.rect.centerx, self.rect.bottom)
        left = (self.rect.left, self.rect.top)
        right = (self.rect.right, self.rect.top)
        pygame.draw.polygon(surface, RED, [tip, left, right])

    def is_off_screen(self):
        return self.rect.top > SCREEN_HEIGHT


# ----------------------------------------------------------------------
# HELPER FUNCTIONS
# ----------------------------------------------------------------------
def draw_text(surface, text, font, color, x, y, center=False):
    """Render and draw text on the given surface."""
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(surf, rect)


def reset_game():
    """Reset all game state variables to their initial values."""
    global player, bullets, enemies, score, spawn_timer, game_over
    player = Player()
    bullets = []
    enemies = []
    score = 0
    spawn_timer = 0
    game_over = False


# ----------------------------------------------------------------------
# INITIAL GAME STATE
# ----------------------------------------------------------------------
player = None
bullets = []
enemies = []
score = 0
spawn_timer = 0
game_over = False
reset_game()  # populate the variables above

# ----------------------------------------------------------------------
# MAIN GAME LOOP
# ----------------------------------------------------------------------
running = True
while running:
    clock.tick(FPS)

    # -------------------- EVENT HANDLING --------------------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if not game_over:
                # Shoot a bullet from the ship's nose
                if event.key == pygame.K_SPACE:
                    bullets.append(Bullet(player.rect.centerx, player.rect.top))
            else:
                # Restart the game
                if event.key == pygame.K_r:
                    reset_game()

    if not game_over:
        # -------------------- UPDATE --------------------
        keys = pygame.key.get_pressed()
        player.move(keys)

        # Update bullets and remove ones that leave the screen
        for bullet in bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                bullets.remove(bullet)

        # Spawn new enemies at intervals
        spawn_timer += 1
        if spawn_timer >= ENEMY_SPAWN_RATE:
            enemies.append(Enemy())
            spawn_timer = 0

        # Update enemies and remove ones that leave the screen
        for enemy in enemies[:]:
            enemy.update()
            if enemy.is_off_screen():
                enemies.remove(enemy)

        # -------------------- COLLISION DETECTION --------------------
        # Bullet vs Enemy
        for bullet in bullets[:]:
            for enemy in enemies[:]:
                if bullet.rect.colliderect(enemy.rect):
                    bullets.remove(bullet)
                    enemies.remove(enemy)
                    score += 10
                    break  # bullet is gone, stop checking other enemies

        # Enemy vs Player
        for enemy in enemies:
            if enemy.rect.colliderect(player.rect):
                game_over = True
                break

    # -------------------- DRAWING --------------------
    screen.fill(BLACK)

    if not game_over:
        player.draw(screen)
        for bullet in bullets:
            bullet.draw(screen)
        for enemy in enemies:
            enemy.draw(screen)

        draw_text(screen, f"Score: {score}", font_small, WHITE, 10, 10)
    else:
        # Game Over screen
        draw_text(screen, "GAME OVER", font_large, RED,
                   SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60, center=True)
        draw_text(screen, f"Final Score: {score}", font_small, WHITE,
                   SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, center=True)
        draw_text(screen, "Press R to Restart", font_small, GRAY,
                   SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40, center=True)

    pygame.display.flip()

# ----------------------------------------------------------------------
# CLEANUP
# ----------------------------------------------------------------------
pygame.quit()
sys.exit()
import pygame
import sys

pygame.init()

# --- SETTINGS ---
WIDTH, HEIGHT = 960, 540
FPS = 60

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Crocanoodles - Croca vs Tyrannoghetti")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (80, 200, 120)
RED = (255, 80, 60)
ORANGE = (255, 150, 50)
GRAY = (60, 60, 60)
BLUE = (100, 150, 255)

# --- PLAYER (CROCA) ---
PLAYER_WIDTH, PLAYER_HEIGHT = 60, 40
PLAYER_SPEED = 5
FIRE_DURATION = 120      # frames of fire mode
FIRE_COOLDOWN = 10       # frames between fire shots

# --- ENEMY (TYRANNOGHETTI DUMMY) ---
ENEMY_WIDTH, ENEMY_HEIGHT = 120, 120

# --- TOUCH BUTTONS ---
BUTTON_WIDTH, BUTTON_HEIGHT = 70, 70
BUTTON_MARGIN = 10

# Create button rects
LEFT_BTN = pygame.Rect(BUTTON_MARGIN, HEIGHT - BUTTON_HEIGHT - BUTTON_MARGIN, BUTTON_WIDTH, BUTTON_HEIGHT)
RIGHT_BTN = pygame.Rect(BUTTON_MARGIN + BUTTON_WIDTH + BUTTON_MARGIN, HEIGHT - BUTTON_HEIGHT - BUTTON_MARGIN, BUTTON_WIDTH, BUTTON_HEIGHT)
JUMP_BTN = pygame.Rect(WIDTH - BUTTON_MARGIN - BUTTON_WIDTH - BUTTON_MARGIN - BUTTON_WIDTH, HEIGHT - BUTTON_HEIGHT - BUTTON_MARGIN, BUTTON_WIDTH, BUTTON_HEIGHT)
FIRE_BTN = pygame.Rect(WIDTH - BUTTON_MARGIN - BUTTON_WIDTH, HEIGHT - BUTTON_HEIGHT - BUTTON_MARGIN, BUTTON_WIDTH, BUTTON_HEIGHT)

clock = pygame.time.Clock()


class Croca:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.color = GREEN
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False

        self.gravity = 0.6
        self.jump_strength = -12

        self.fire_mode = False
        self.fire_timer = 0
        self.fire_cooldown_timer = 0

    def handle_input(self, keys, touch_left=False, touch_right=False, touch_jump=False):
        self.vel_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a] or touch_left:
            self.vel_x = -PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d] or touch_right:
            self.vel_x = PLAYER_SPEED

        if (keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_SPACE] or touch_jump) and self.on_ground:
            self.vel_y = self.jump_strength
            self.on_ground = False

    def update(self, platforms):
        # Horizontal
        self.rect.x += self.vel_x

        # Vertical
        self.vel_y += self.gravity
        self.rect.y += self.vel_y

        # Simple ground/platform collision
        self.on_ground = False
        for p in platforms:
            if self.rect.colliderect(p):
                if self.vel_y > 0:
                    self.rect.bottom = p.top
                    self.vel_y = 0
                    self.on_ground = True

        # Fire mode timer
        if self.fire_mode:
            self.fire_timer -= 1
            if self.fire_timer <= 0:
                self.fire_mode = False

        if self.fire_cooldown_timer > 0:
            self.fire_cooldown_timer -= 1

    def draw(self, surf):
        color = ORANGE if self.fire_mode else self.color
        pygame.draw.rect(surf, color, self.rect)

    def eat_spicy_noodles(self):
        self.fire_mode = True
        self.fire_timer = FIRE_DURATION

    def can_fire(self):
        return self.fire_mode and self.fire_cooldown_timer == 0

    def fire(self):
        self.fire_cooldown_timer = FIRE_COOLDOWN
        # Fire comes from Croca's front
        direction = 1  # always right for now
        fire_rect = pygame.Rect(
            self.rect.right,
            self.rect.centery - 10,
            80,
            20
        )
        return FireBreath(fire_rect, direction)


class FireBreath:
    def __init__(self, rect, direction):
        self.rect = rect
        self.direction = direction
        self.speed = 12
        self.color = ORANGE
        self.life = 40  # frames

    def update(self):
        self.rect.x += self.speed * self.direction
        self.life -= 1

    def draw(self, surf):
        pygame.draw.rect(surf, self.color, self.rect)

    def is_dead(self):
        return self.life <= 0


class TyrannoghettiDummy:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, ENEMY_WIDTH, ENEMY_HEIGHT)
        self.color = RED
        self.hp = 10

    def draw(self, surf):
        pygame.draw.rect(surf, self.color, self.rect)

    def hit(self, dmg=1):
        self.hp -= dmg
        if self.hp < 0:
            self.hp = 0

    def is_dead(self):
        return self.hp <= 0


def draw_button(surf, rect, text, pressed=False):
    color = BLUE if not pressed else (80, 120, 200)
    pygame.draw.rect(surf, color, rect)
    pygame.draw.rect(surf, WHITE, rect, 2)
    
    font = pygame.font.SysFont("arial", 16, bold=True)
    text_surf = font.render(text, True, WHITE)
    text_rect = text_surf.get_rect(center=rect.center)
    surf.blit(text_surf, text_rect)


def main():
    croca = Croca(100, HEIGHT - 200)
    enemy = TyrannoghettiDummy(WIDTH - 250, HEIGHT - 240)

    # Simple ground
    ground = pygame.Rect(0, HEIGHT - 100, WIDTH, 100)
    platforms = [ground]

    fire_projectiles = []

    # Spicy noodle pickup
    spicy_noodle = pygame.Rect(350, HEIGHT - 150, 30, 20)

    font = pygame.font.SysFont("arial", 24)
    
    # Track touched buttons
    touch_left = False
    touch_right = False
    touch_jump = False

    running = True
    while running:
        clock.tick(FPS)

        # Reset touch inputs
        touch_left = False
        touch_right = False
        touch_jump = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Handle mouse/touch events
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                if LEFT_BTN.collidepoint(pos):
                    touch_left = True
                if RIGHT_BTN.collidepoint(pos):
                    touch_right = True
                if JUMP_BTN.collidepoint(pos):
                    touch_jump = True
                if FIRE_BTN.collidepoint(pos):
                    if croca.can_fire():
                        fire_projectiles.append(croca.fire())
            
            if event.type == pygame.MOUSEMOTION:
                pos = event.pos
                if LEFT_BTN.collidepoint(pos):
                    touch_left = True
                if RIGHT_BTN.collidepoint(pos):
                    touch_right = True
                if JUMP_BTN.collidepoint(pos):
                    touch_jump = True

        keys = pygame.key.get_pressed()
        croca.handle_input(keys, touch_left, touch_right, touch_jump)

        croca.update(platforms)

        # Check spicy noodle pickup
        if spicy_noodle and croca.rect.colliderect(spicy_noodle):
            croca.eat_spicy_noodles()
            spicy_noodle = None

        # Update fire projectiles
        for fire in fire_projectiles[:]:
            fire.update()
            # Hit enemy
            if enemy and fire.rect.colliderect(enemy.rect):
                enemy.hit()
                fire_projectiles.remove(fire)
                continue
            if fire.is_dead():
                fire_projectiles.remove(fire)

        # Clear screen
        WIN.fill(BLACK)

        # Draw ground
        pygame.draw.rect(WIN, GRAY, ground)

        # Draw spicy noodle pickup
        if spicy_noodle:
            pygame.draw.rect(WIN, (255, 0, 0), spicy_noodle)

        # Draw Croca
        croca.draw(WIN)

        # Draw enemy
        if enemy and not enemy.is_dead():
            enemy.draw(WIN)
            hp_text = font.render(f"Tyrannoghetti HP: {enemy.hp}", True, WHITE)
            WIN.blit(hp_text, (WIDTH - 280, 20))
        else:
            win_text = font.render("Tyrannoghetti defeated! (dummy)", True, WHITE)
            WIN.blit(win_text, (WIDTH // 2 - 200, 40))

        # Draw fire
        for fire in fire_projectiles:
            fire.draw(WIN)

        # UI
        mode_text = "FIRE MODE" if croca.fire_mode else "NORMAL"
        ui_text = font.render(f"Mode: {mode_text}", True, WHITE)
        WIN.blit(ui_text, (20, 20))

        # Draw touch buttons
        draw_button(WIN, LEFT_BTN, "←", touch_left)
        draw_button(WIN, RIGHT_BTN, "→", touch_right)
        draw_button(WIN, JUMP_BTN, "JUMP", touch_jump)
        draw_button(WIN, FIRE_BTN, "FIRE", croca.fire_mode)

        pygame.display.flip()

    pygame.quit()
sys.exit()


if __name__ == "__main__":
    main()
import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Firecracker Defense Game")

# Fonts
font = pygame.font.SysFont("Arial", 24)
large_font = pygame.font.SysFont("Arial", 48)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)
DARK_BLUE = (0, 0, 50)
GRAY = (100, 100, 100)
LIGHT_BLUE = (173, 216, 230)
GOLD = (255, 215, 0)

COLORS = [RED, GREEN, BLUE, YELLOW, PURPLE, ORANGE, PINK, CYAN]

# Particle class
class Particle:
    def __init__(self, x, y, color, velocity_x, velocity_y, lifetime):
        self.x = x
        self.y = y
        self.color = color
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.lifetime = lifetime
        self.initial_lifetime = lifetime

    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.velocity_y += 0.1  # Gravity
        self.lifetime -= 1

    def draw(self, screen):
        alpha = int(255 * (self.lifetime / self.initial_lifetime))
        color_with_alpha = (*self.color, alpha)
        pygame.draw.circle(screen, color_with_alpha, (int(self.x), int(self.y)), 3)

# Enemy class
class Enemy:
    def __init__(self):
        self.x = random.randint(0, WIDTH - 30)
        self.y = random.randint(50, 200)
        self.size = 30
        self.speed = random.uniform(1, 3)
        self.direction = random.choice([-1, 1])
        self.shoot_timer = random.randint(60, 180)  # Shoot every 1-3 seconds
        self.pulse_timer = 0
        self.pulse_size = 0

    def update(self):
        self.x += self.speed * self.direction
        if self.x <= 0 or self.x >= WIDTH - self.size:
            self.direction *= -1
        self.shoot_timer -= 1
        self.pulse_timer += 1
        self.pulse_size = math.sin(self.pulse_timer * 0.1) * 2

    def draw(self, screen):
        # Draw enemy as a more detailed shape with pulsing animation
        pulse_offset = int(self.pulse_size)
        pygame.draw.rect(screen, RED, (self.x - pulse_offset, self.y - pulse_offset, self.size + pulse_offset*2, self.size + pulse_offset*2))
        # Add some details
        pygame.draw.circle(screen, (200, 0, 0), (int(self.x + self.size//2), int(self.y + self.size//2)), 8 + pulse_offset)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.size//2 - 3), int(self.y + self.size//2 - 2)), 2)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.size//2 + 3), int(self.y + self.size//2 - 2)), 2)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

    def can_shoot(self):
        return self.shoot_timer <= 0

    def reset_shoot_timer(self):
        self.shoot_timer = random.randint(60, 180)

# EnemyBullet class
class EnemyBullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity_y = 8  # Move downwards
        self.size = 6

    def update(self):
        self.y += self.velocity_y

    def draw(self, screen):
        pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.size)

    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size, self.size * 2, self.size * 2)

# Bullet class (replaces Cracker for shooting mechanics)
class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity_y = -15  # Faster, straighter shot
        self.exploded = False
        self.particles = []

    def update(self):
        if not self.exploded:
            self.y += self.velocity_y
            if self.y < 0:  # Explode when reaching top
                self.explode()
        else:
            for particle in self.particles[:]:
                particle.update()
                if particle.lifetime <= 0:
                    self.particles.remove(particle)

    def explode(self):
        self.exploded = True
        num_particles = random.randint(10, 15)  # Reduced number
        for _ in range(num_particles):
            angle = random.uniform(-math.pi/6, math.pi/6)  # Further narrowed angle range (60 degrees total)
            speed = random.uniform(2, 6)  # Reduced speed range
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed
            color = random.choice(COLORS)
            lifetime = random.randint(30, 60)  # Shorter lifetime
            particle = Particle(self.x, self.y, color, velocity_x, velocity_y, lifetime)
            self.particles.append(particle)

    def draw(self, screen):
        if not self.exploded:
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 4)
        else:
            for particle in self.particles:
                particle.draw(screen)



# Button class
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False

    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, mouse_pos, mouse_click):
        return self.rect.collidepoint(mouse_pos) and mouse_click

# Start menu
def show_start_menu():
    play_button = Button(WIDTH // 2 - 100, HEIGHT // 2 - 50, 200, 50, "Play Game", GREEN, (0, 200, 0))
    exit_button = Button(WIDTH // 2 - 100, HEIGHT // 2 + 20, 200, 50, "Exit Game", RED, (200, 0, 0))

    while True:
        screen.fill(DARK_BLUE)
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_click = True

        play_button.check_hover(mouse_pos)
        exit_button.check_hover(mouse_pos)

        title_text = large_font.render("Firecracker Defense", True, WHITE)
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, HEIGHT // 4))

        play_button.draw(screen)
        exit_button.draw(screen)

        pygame.display.flip()

        if play_button.is_clicked(mouse_pos, mouse_click):
            return True
        elif exit_button.is_clicked(mouse_pos, mouse_click):
            return False

# Game over menu
def show_game_over_menu(final_score):
    restart_button = Button(WIDTH // 2 - 100, HEIGHT // 2 - 50, 200, 50, "Restart Game", GREEN, (0, 200, 0))
    exit_button = Button(WIDTH // 2 - 100, HEIGHT // 2 + 20, 200, 50, "Exit Game", RED, (200, 0, 0))

    while True:
        screen.fill(DARK_BLUE)
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_click = True

        restart_button.check_hover(mouse_pos)
        exit_button.check_hover(mouse_pos)

        game_over_text = large_font.render("Game Over!", True, WHITE)
        screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 4))

        score_text = font.render(f"Final Score: {final_score}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 4 + 60))

        restart_button.draw(screen)
        exit_button.draw(screen)

        pygame.display.flip()

        if restart_button.is_clicked(mouse_pos, mouse_click):
            return True
        elif exit_button.is_clicked(mouse_pos, mouse_click):
            return False

# Win menu
def show_win_menu(final_score):
    restart_button = Button(WIDTH // 2 - 100, HEIGHT // 2 - 50, 200, 50, "Restart Game", GREEN, (0, 200, 0))
    exit_button = Button(WIDTH // 2 - 100, HEIGHT // 2 + 20, 200, 50, "Exit Game", RED, (200, 0, 0))

    while True:
        screen.fill(DARK_BLUE)
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_click = True

        restart_button.check_hover(mouse_pos)
        exit_button.check_hover(mouse_pos)

        win_text = large_font.render("You Win!", True, GOLD)
        screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 4))

        score_text = font.render(f"Final Score: {final_score}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 4 + 60))

        restart_button.draw(screen)
        exit_button.draw(screen)

        pygame.display.flip()

        if restart_button.is_clicked(mouse_pos, mouse_click):
            return True
        elif exit_button.is_clicked(mouse_pos, mouse_click):
            return False

# Main game loop
def main():
    clock = pygame.time.Clock()
    bullets = []
    enemy_bullets = []
    enemies = []
    score = 0
    running = True
    enemy_spawn_timer = 0
    game_over = False
    win = False
    player_health = 3
    powerup_timer = 0
    speed_boost = False
    stars = []
    survival_timer = 0  # Timer for survival in milliseconds
    start_time = pygame.time.get_ticks()
    boss = None
    boss_spawned = False

    # Define movable pothole
    pothole_x = WIDTH // 2
    pothole_y = HEIGHT - 50
    pothole_speed = 5

    # Initialize stars for background
    for _ in range(50):
        stars.append({
            'x': random.randint(0, WIDTH),
            'y': random.randint(0, HEIGHT),
            'speed': random.uniform(0.5, 2),
            'brightness': random.randint(100, 255)
        })

    while running:
        # Update stars for background animation
        for star in stars:
            star['y'] += star['speed']
            if star['y'] > HEIGHT:
                star['y'] = 0
                star['x'] = random.randint(0, WIDTH)

        # Update powerup timer
        if powerup_timer > 0:
            powerup_timer -= 1
            if powerup_timer == 0:
                speed_boost = False
                pothole_speed = 5

        screen.fill(DARK_BLUE)

        # Draw animated star background
        for star in stars:
            pygame.draw.circle(screen, (star['brightness'], star['brightness'], star['brightness']), (int(star['x']), int(star['y'])), 1)

        if not game_over:
            current_time = pygame.time.get_ticks()
            survival_timer = (current_time - start_time) // 1000  # Convert to seconds

            # Check for win condition after 1 minute (60 seconds)
            if survival_timer >= 60:
                win = True
                game_over = True  # Trigger win screen

            # Spawn enemies
            enemy_spawn_timer += 1
            if enemy_spawn_timer >= 60:  # Spawn every 1 second at 60 FPS for multiple enemies
                enemies.append(Enemy())
                enemy_spawn_timer = 0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            # Handle continuous key presses for pothole movement
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] and pothole_x > 20:
                pothole_x -= pothole_speed
            if keys[pygame.K_RIGHT] and pothole_x < WIDTH - 20:
                pothole_x += pothole_speed
            if keys[pygame.K_SPACE]:
                # Launch bullet from pothole
                bullet = Bullet(pothole_x, pothole_y)
                bullets.append(bullet)

            # Update boss if present
            if boss:
                boss.update()
                if boss.can_shoot():
                    # Boss shoots multiple bullets
                    for i in range(3):
                        enemy_bullet = EnemyBullet(boss.x + boss.size // 2 + (i - 1) * 20, boss.y + boss.size)
                        enemy_bullets.append(enemy_bullet)
                    boss.reset_shoot_timer()

            # Update enemies and enemy shooting
            for enemy in enemies[:]:
                enemy.update()
                if enemy.can_shoot():
                    enemy_bullet = EnemyBullet(enemy.x + enemy.size // 2, enemy.y + enemy.size)
                    enemy_bullets.append(enemy_bullet)
                    enemy.reset_shoot_timer()

            # Update enemy bullets and check collision with player
            for enemy_bullet in enemy_bullets[:]:
                enemy_bullet.update()
                if enemy_bullet.y > HEIGHT:
                    enemy_bullets.remove(enemy_bullet)
                else:
                    player_rect = pygame.Rect(pothole_x - 10, pothole_y - 10, 20, 20)
                    if player_rect.colliderect(enemy_bullet.get_rect()):
                        player_health -= 1
                        enemy_bullets.remove(enemy_bullet)
                        if player_health <= 0:
                            game_over = True
                        break

            # Spawn power-ups occasionally
            if random.randint(1, 500) == 1 and not speed_boost:  # Rare chance
                # Speed boost power-up
                speed_boost = True
                powerup_timer = 300  # 5 seconds at 60 FPS
                pothole_speed = 10

            # Update bullets and check collisions
            for bullet in bullets[:]:
                bullet.update()
                if bullet.exploded:
                    # Check collision with boss
                    if boss:
                        boss_rect = boss.get_rect()
                        for particle in bullet.particles:
                            particle_rect = pygame.Rect(particle.x - 3, particle.y - 3, 6, 6)
                            if boss_rect.colliderect(particle_rect):
                                boss.health -= 1
                                if boss.health <= 0:
                                    score += 100  # Bonus for defeating boss
                                    boss = None
                                    boss_spawned = False
                                    survival_timer = 0  # Reset timer for next boss
                                break
                    # Check collision with enemies
                    for enemy in enemies[:]:
                        enemy_rect = enemy.get_rect()
                        for particle in bullet.particles:
                            particle_rect = pygame.Rect(particle.x - 3, particle.y - 3, 6, 6)
                            if enemy_rect.colliderect(particle_rect):
                                enemies.remove(enemy)
                                score += 10
                                break
                if bullet.exploded and not bullet.particles:
                    bullets.remove(bullet)

        else:
            # Game over state
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

        # Draw boss if present
        if boss:
            boss.draw(screen)

        # Draw enemies
        for enemy in enemies:
            enemy.draw(screen)

        # Draw enemy bullets
        for enemy_bullet in enemy_bullets:
            enemy_bullet.draw(screen)

        # Draw bullets
        for bullet in bullets:
            bullet.draw(screen)

        # Draw beautiful player character with walking animation
        walk_offset = math.sin(pygame.time.get_ticks() * 0.01) * 2
        # Body
        pygame.draw.circle(screen, (0, 150, 255), (pothole_x, pothole_y + int(walk_offset)), 12)
        # Head
        pygame.draw.circle(screen, (255, 220, 177), (pothole_x, pothole_y - 15 + int(walk_offset)), 8)
        # Eyes
        pygame.draw.circle(screen, BLACK, (pothole_x - 3, pothole_y - 17 + int(walk_offset)), 1)
        pygame.draw.circle(screen, BLACK, (pothole_x + 3, pothole_y - 17 + int(walk_offset)), 1)
        # Mouth
        pygame.draw.arc(screen, BLACK, (pothole_x - 2, pothole_y - 14 + int(walk_offset), 4, 3), math.pi, 2*math.pi, 1)
        # Arms with animation
        arm_offset = math.sin(pygame.time.get_ticks() * 0.02) * 3
        pygame.draw.line(screen, (255, 220, 177), (pothole_x - 8, pothole_y - 5 + int(walk_offset) + int(arm_offset)), (pothole_x - 12, pothole_y + int(walk_offset)), 2)
        pygame.draw.line(screen, (255, 220, 177), (pothole_x + 8, pothole_y - 5 + int(walk_offset) - int(arm_offset)), (pothole_x + 12, pothole_y + int(walk_offset)), 2)

        # Draw health bar
        pygame.draw.rect(screen, GRAY, (WIDTH - 120, 10, 100, 20))
        pygame.draw.rect(screen, GREEN, (WIDTH - 120, 10, player_health * 33, 20))
        pygame.draw.rect(screen, WHITE, (WIDTH - 120, 10, 100, 20), 2)

        # Draw UI
        score_text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        # Draw timer
        timer_text = font.render(f"Time: {survival_timer}s", True, WHITE)
        screen.blit(timer_text, (WIDTH // 2 - timer_text.get_width() // 2, 10))

        if not game_over:
            instructions = font.render("Use LEFT/RIGHT arrows to move, SPACE to shoot", True, WHITE)
            screen.blit(instructions, (WIDTH // 2 - instructions.get_width() // 2, HEIGHT - 30))
        else:
            if win:
                win_text = large_font.render("You Win!", True, GOLD)
                screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 100))

                restart_text = font.render("Click to restart or exit", True, WHITE)
                screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 - 50))
            else:
                game_over_text = large_font.render("Game Over!", True, RED)
                screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 100))

                restart_text = font.render("Click to restart or exit", True, WHITE)
                screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 - 50))

        pygame.display.flip()
        clock.tick(60)

        if game_over:
            if win:
                if show_win_menu(score):
                    # Restart game
                    bullets = []
                    enemy_bullets = []
                    enemies = []
                    boss = None
                    score = 0
                    game_over = False
                    win = False
                    enemy_spawn_timer = 0
                    pothole_x = WIDTH // 2
                    player_health = 3
                    powerup_timer = 0
                    speed_boost = False
                    survival_timer = 0
                    boss_spawned = False
                else:
                    running = False
            else:
                if show_game_over_menu(score):
                    # Restart game
                    bullets = []
                    enemy_bullets = []
                    enemies = []
                    boss = None
                    score = 0
                    game_over = False
                    enemy_spawn_timer = 0
                    pothole_x = WIDTH // 2
                    player_health = 3
                    powerup_timer = 0
                    speed_boost = False
                    survival_timer = 0
                    boss_spawned = False
                else:
                    running = False

    pygame.quit()

if __name__ == "__main__":
    if show_start_menu():
        main()

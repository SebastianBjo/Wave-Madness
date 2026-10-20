import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Top-Down Combat Game - Waves & Shop")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PLAYER_COLOR = (50, 205, 50)  # Green
ENEMY_COLOR = (255, 0, 0)     # Red
BULLET_COLOR = (255, 255, 0)  # Yellow
HEALTH_RED = (200, 50, 50)
HEALTH_GREEN = (50, 200, 50)
GOLD_COLOR = (255, 215, 0)
SHOP_BG = (40, 40, 80)
SHOP_TEXT = (200, 200, 255)

# Player settings
PLAYER_SIZE = 20
PLAYER_SPEED = 3
PLAYER_MAX_HEALTH = 100

# Dash settings
DASH_COOLDOWN = 1000  # milliseconds
DASH_DISTANCE = 100

# Shooting settings
SHOOT_COOLDOWN = 500  # milliseconds
BULLET_SPEED = 7
BASE_DAMAGE = 10

# Enemy settings
ENEMY_SIZE = 20
BASE_ENEMY_SPEED = 2
BASE_ENEMY_SPAWN_TIME = 2000  # milliseconds
BASE_ENEMIES_PER_WAVE = 5

WEAPONS = {
    "pistol": {
        "label": "Pistol",
        "damage": 12,
        "cooldown": 400,
        "bullet_speed": 9,
        "pellets": 1,
        "spread": 0.0,
        "quirk": "Reliable, accurate, and steady.",
    },
    "rifle": {
        "label": "Rifle",
        "damage": 18,
        "cooldown": 210,
        "bullet_speed": 10,
        "pellets": 1,
        "spread": 0.12,
        "quirk": "Fast, precise shots with light recoil.",
    },
    "shotgun": {
        "label": "Shotgun",
        "damage": 8,
        "cooldown": 700,
        "bullet_speed": 8,
        "pellets": 6,
        "spread": 0.8,
        "quirk": "Bursts multiple pellets and excels at close range.",
    },
    "minigun": {
        "label": "Minigun",
        "damage": 5,
        "cooldown": 90,
        "bullet_speed": 9,
        "pellets": 1,
        "spread": 0.25,
        "quirk": "Blazing fire rate but overheats after sustained use.",
    },
}

# Setup clock
clock = pygame.time.Clock()

# Fonts for text
font_small = pygame.font.SysFont(None, 20)
font_medium = pygame.font.SysFont(None, 28)
font_large = pygame.font.SysFont(None, 36)

# Helper functions
def draw_text(text, x, y, font=font_small, color=WHITE):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))


def draw_health_bar(x, y, current_health, max_health, width=150, height=20):
    """Draw a health bar"""
    # Background
    pygame.draw.rect(screen, HEALTH_RED, (x, y, width, height))
    # Health
    health_width = (current_health / max_health) * width
    pygame.draw.rect(screen, HEALTH_GREEN, (x, y, health_width, height))
    # Border
    pygame.draw.rect(screen, WHITE, (x, y, width, height), 2)


def draw_button(x, y, width, height, text, font=font_small, hover=False):
    """Draw a button and return its rect"""
    color = (100, 100, 200) if hover else (50, 50, 150)
    pygame.draw.rect(screen, color, (x, y, width, height))
    pygame.draw.rect(screen, WHITE, (x, y, width, height), 2)
    text_img = font.render(text, True, WHITE)
    text_rect = text_img.get_rect(center=(x + width//2, y + height//2))
    screen.blit(text_img, text_rect)
    return pygame.Rect(x, y, width, height)


# Player class
class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH//2, HEIGHT//2, PLAYER_SIZE, PLAYER_SIZE)
        self.speed = PLAYER_SPEED
        self.last_dash_time = 0
        self.last_shot_time = 0
        self.dash_cooldown = DASH_COOLDOWN
        self.shoot_cooldown = SHOOT_COOLDOWN
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        self.currency = 0
        self.weapon_name = "pistol"
        self.weapon_heat = 0
        self.upgrades = {
            'fire_rate': 1,  # multiplier
            'damage': 1,
            'health': 0,  # additional health from upgrades
        }

    def update_weapon_state(self):
        if self.weapon_name == "minigun":
            self.weapon_heat = max(0, self.weapon_heat - 0.6)
        else:
            self.weapon_heat = max(0, self.weapon_heat - 0.2)

    def change_weapon(self, weapon_name):
        if weapon_name in WEAPONS:
            self.weapon_name = weapon_name
            self.weapon_heat = min(100, self.weapon_heat)

    def get_weapon_stats(self):
        return WEAPONS[self.weapon_name]

    def move(self, keys_pressed):
        dir_x, dir_y = 0, 0
        if keys_pressed[pygame.K_w]:
            dir_y = -1
        if keys_pressed[pygame.K_s]:
            dir_y = 1
        if keys_pressed[pygame.K_a]:
            dir_x = -1
        if keys_pressed[pygame.K_d]:
            dir_x = 1
        dir_vector = pygame.Vector2(dir_x, dir_y)
        if dir_vector.length() != 0:
            dir_vector = dir_vector.normalize()
            self.rect.x += dir_vector.x * self.speed
            self.rect.y += dir_vector.y * self.speed

        # Keep player in bounds
        self.rect.x = max(0, min(self.rect.x, WIDTH - PLAYER_SIZE))
        self.rect.y = max(0, min(self.rect.y, HEIGHT - PLAYER_SIZE))

    def dash(self, keys_pressed):
        now = pygame.time.get_ticks()
        if now - self.last_dash_time >= self.dash_cooldown:
            dir_x, dir_y = 0, 0
            if keys_pressed[pygame.K_w]:
                dir_y = -1
            if keys_pressed[pygame.K_s]:
                dir_y = 1
            if keys_pressed[pygame.K_a]:
                dir_x = -1
            if keys_pressed[pygame.K_d]:
                dir_x = 1
            direction = pygame.Vector2(dir_x, dir_y)
            if direction.length() != 0:
                direction = direction.normalize()
                self.rect.x += direction.x * DASH_DISTANCE
                self.rect.y += direction.y * DASH_DISTANCE
                self.last_dash_time = now

        # Keep player in bounds
        self.rect.x = max(0, min(self.rect.x, WIDTH - PLAYER_SIZE))
        self.rect.y = max(0, min(self.rect.y, HEIGHT - PLAYER_SIZE))

    def shoot(self, mouse_pos, bullets):
        now = pygame.time.get_ticks()
        weapon = self.get_weapon_stats()
        cooldown = (weapon["cooldown"] / self.upgrades['fire_rate'])

        if self.weapon_name == "minigun" and self.weapon_heat >= 100:
            return

        if now - self.last_shot_time >= cooldown:
            target_vector = pygame.Vector2(mouse_pos) - pygame.Vector2(self.rect.center)
            if target_vector.length() != 0:
                base_direction = target_vector.normalize()
                for pellet_index in range(weapon["pellets"]):
                    angle_offset = 0
                    if weapon["pellets"] > 1:
                        angle_offset = random.uniform(-weapon["spread"], weapon["spread"])
                    angle = math.atan2(base_direction.y, base_direction.x) + angle_offset
                    direction = pygame.Vector2(math.cos(angle), math.sin(angle))
                    damage = weapon["damage"] * self.upgrades['damage']
                    if weapon["pellets"] > 1:
                        damage *= 0.85

                    bullets.append(Bullet(
                        self.rect.centerx,
                        self.rect.centery,
                        direction,
                        damage,
                        speed=weapon["bullet_speed"]
                    ))

                self.last_shot_time = now

                if self.weapon_name == "minigun":
                    self.weapon_heat = min(100, self.weapon_heat + 18)

    def take_damage(self, damage):
        self.health -= damage
        self.health = max(0, self.health)

    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)

    def draw(self):
        pygame.draw.rect(screen, PLAYER_COLOR, self.rect)
        pygame.draw.circle(screen, WHITE, self.rect.center, PLAYER_SIZE // 2, 2)


# Bullet class
class Bullet:
    def __init__(self, x, y, direction, damage=BASE_DAMAGE, speed=BULLET_SPEED):
        self.rect = pygame.Rect(x, y, 5, 5)
        self.direction = direction
        self.speed = speed
        self.damage = damage

    def update(self):
        self.rect.x += self.direction.x * self.speed
        self.rect.y += self.direction.y * self.speed

    def draw(self):
        pygame.draw.rect(screen, BULLET_COLOR, self.rect)


# Enemy class
class Enemy:
    def __init__(self, wave_number=1):
        self.rect = pygame.Rect(
            random.randint(0, WIDTH - ENEMY_SIZE),
            random.randint(0, HEIGHT - ENEMY_SIZE),
            ENEMY_SIZE,
            ENEMY_SIZE
        )
        # Scale difficulty with waves
        self.speed = BASE_ENEMY_SPEED + (wave_number * 0.3)
        self.health = 20 + (wave_number * 5)
        self.max_health = self.health
        self.gold_value = 10 + (wave_number * 5)

    def update(self, player_pos):
        direction = pygame.Vector2(player_pos) - pygame.Vector2(self.rect.center)
        if direction.length() != 0:
            direction = direction.normalize()
            self.rect.x += direction.x * self.speed
            self.rect.y += direction.y * self.speed

    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0

    def draw(self):
        pygame.draw.rect(screen, ENEMY_COLOR, self.rect)
        # Draw health bar above enemy
        health_bar_width = ENEMY_SIZE
        draw_health_bar(self.rect.x, self.rect.y - 8, self.health, self.max_health, health_bar_width, 4)


# Shop class
class Shop:
    def __init__(self):
        self.visible = False
        self.upgrades = {
            'fire_rate': {'cost': 50, 'level': 1, 'max_level': 5},
            'damage': {'cost': 75, 'level': 1, 'max_level': 5},
            'health': {'cost': 100, 'level': 1, 'max_level': 3},
        }

    def draw(self, player):
        if not self.visible:
            return

        # Draw semi-transparent background
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        # Draw shop panel
        panel_width = 500
        panel_height = 400
        panel_x = (WIDTH - panel_width) // 2
        panel_y = (HEIGHT - panel_height) // 2

        pygame.draw.rect(screen, SHOP_BG, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, SHOP_TEXT, (panel_x, panel_y, panel_width, panel_height), 3)

        # Title
        draw_text("SHOP", panel_x + panel_width // 2 - 30, panel_y + 10, font_large, GOLD_COLOR)

        # Currency display
        draw_text(f"Gold: {player.currency}", panel_x + 20, panel_y + 50, font_medium, GOLD_COLOR)

        # Upgrade buttons
        button_y = panel_y + 100
        button_height = 70
        button_spacing = 10

        for i, (upgrade_name, upgrade_info) in enumerate(self.upgrades.items()):
            y = button_y + i * (button_height + button_spacing)
            cost = upgrade_info['cost']
            level = upgrade_info['level']
            max_level = upgrade_info['max_level']

            # Draw upgrade info
            draw_text(f"{upgrade_name.upper()} - Level {level}/{max_level}", panel_x + 20, y, font_small, SHOP_TEXT)
            draw_text(f"Cost: {cost} Gold", panel_x + 20, y + 20, font_small, GOLD_COLOR)

            # Draw buy button
            button_rect = draw_button(panel_x + 350, y, 130, 50, "Buy", font_small, False)
            if level >= max_level:
                draw_text("MAX", button_rect.centerx - 15, button_rect.centery - 10, font_small, (100, 100, 100))

        # Close button
        close_button = draw_button(panel_x + 20, panel_y + panel_height - 50, 460, 40, "Close (Press Q)", font_small, False)

    def buy_upgrade(self, upgrade_name, player):
        if upgrade_name not in self.upgrades:
            return False

        upgrade = self.upgrades[upgrade_name]
        if upgrade['level'] >= upgrade['max_level']:
            return False

        if player.currency >= upgrade['cost']:
            player.currency -= upgrade['cost']
            upgrade['level'] += 1
            upgrade['cost'] = int(upgrade['cost'] * 1.3)  # Increase cost for next level

            # Apply upgrade to player
            if upgrade_name == 'fire_rate':
                player.upgrades['fire_rate'] = 1 + (upgrade['level'] - 1) * 0.2
            elif upgrade_name == 'damage':
                player.upgrades['damage'] = 1 + (upgrade['level'] - 1) * 0.3
            elif upgrade_name == 'health':
                health_increase = 20 * (upgrade['level'] - 1)
                player.max_health = PLAYER_MAX_HEALTH + health_increase
                player.health = player.max_health

            return True
        return False


# Main game function
def main():
    player = Player()
    bullets = []
    enemies = []
    shop = Shop()

    last_enemy_spawn = pygame.time.get_ticks()
    wave_number = 1
    enemies_killed_this_wave = 0
    enemies_needed_for_wave = BASE_ENEMIES_PER_WAVE
    wave_start_time = pygame.time.get_ticks()

    game_over = False

    running = True
    while running:
        clock.tick(60)
        screen.fill(BLACK)
        now = pygame.time.get_ticks()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    shop.visible = not shop.visible
                elif event.key == pygame.K_1:
                    player.change_weapon("pistol")
                elif event.key == pygame.K_2:
                    player.change_weapon("rifle")
                elif event.key == pygame.K_3:
                    player.change_weapon("shotgun")
                elif event.key == pygame.K_4:
                    player.change_weapon("minigun")
                elif event.key == pygame.K_r and game_over:
                    # Reset game
                    player = Player()
                    bullets = []
                    enemies = []
                    shop = Shop()
                    last_enemy_spawn = pygame.time.get_ticks()
                    wave_number = 1
                    enemies_killed_this_wave = 0
                    enemies_needed_for_wave = BASE_ENEMIES_PER_WAVE
                    wave_start_time = pygame.time.get_ticks()
                    game_over = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if shop.visible:
                    mouse_pos = pygame.mouse.get_pos()
                    # Check upgrade buttons
                    for i, upgrade_name in enumerate(shop.upgrades.keys()):
                        button_y = 200 + i * 80
                        button_rect = pygame.Rect(650, button_y, 130, 50)
                        if button_rect.collidepoint(mouse_pos):
                            shop.buy_upgrade(upgrade_name, player)

        if not game_over and not shop.visible:
            keys_pressed = pygame.key.get_pressed()
            player.update_weapon_state()

            # Movement
            player.move(keys_pressed)

            # Dash
            if keys_pressed[pygame.K_e]:
                player.dash(keys_pressed)

            # Shooting
            mouse_pos = pygame.mouse.get_pos()
            mouse_pressed = pygame.mouse.get_pressed()
            if mouse_pressed[0]:
                player.shoot(mouse_pos, bullets)

            # Spawn enemies
            spawn_rate = max(500, BASE_ENEMY_SPAWN_TIME - (wave_number * 100))
            if now - last_enemy_spawn >= spawn_rate and len(enemies) < BASE_ENEMIES_PER_WAVE + wave_number * 2:
                enemies.append(Enemy(wave_number))
                last_enemy_spawn = now

            # Update bullets
            for bullet in bullets[:]:
                bullet.update()
                if (bullet.rect.x < 0 or bullet.rect.x > WIDTH or
                    bullet.rect.y < 0 or bullet.rect.y > HEIGHT):
                    bullets.remove(bullet)

            # Update enemies
            for enemy in enemies[:]:
                enemy.update(player.rect.center)

            # Check for collisions
            for enemy in enemies[:]:
                if enemy.rect.colliderect(player.rect):
                    player.take_damage(10)
                    enemies.remove(enemy)
                    if player.health <= 0:
                        game_over = True

                for bullet in bullets[:]:
                    if enemy.rect.colliderect(bullet.rect):
                        if enemy.take_damage(bullet.damage):
                            enemies.remove(enemy)
                            enemies_killed_this_wave += 1
                            player.currency += enemy.gold_value
                            if bullet in bullets:
                                bullets.remove(bullet)
                            break
                        elif bullet in bullets:
                            bullets.remove(bullet)
                        break

            # Check wave progression
            if enemies_killed_this_wave >= enemies_needed_for_wave and len(enemies) == 0:
                wave_number += 1
                enemies_needed_for_wave = BASE_ENEMIES_PER_WAVE + (wave_number - 1) * 3
                enemies_killed_this_wave = 0
                wave_start_time = now

        # Draw everything
        if not game_over:
            player.draw()
            for bullet in bullets:
                bullet.draw()
            for enemy in enemies:
                enemy.draw()

        # Draw UI
        draw_text("WASD: Move | E: Dash | Click: Shoot | Q: Shop", 10, 10, font_small)
        draw_text(f"Wave: {wave_number}", 10, 35, font_medium)
        draw_text(f"Enemies Killed: {enemies_killed_this_wave}/{enemies_needed_for_wave}", 10, 65, font_small)
        draw_text(f"Gold: {player.currency}", WIDTH - 200, 10, font_medium, GOLD_COLOR)

        current_weapon = WEAPONS[player.weapon_name]
        draw_text(f"Weapon: {current_weapon['label']} (1-4 to swap)", 10, 150, font_medium)
        draw_text(current_weapon["quirk"], 10, 180, font_small, (200, 200, 200))
        if player.weapon_name == "minigun":
            draw_text(f"Heat: {int(player.weapon_heat)}%", 10, 205, font_small, (255, 180, 50))

        # Draw player health bar
        draw_text("Health:", 10, 90, font_small)
        draw_health_bar(10, 110, player.health, player.max_health, 200, 25)

        # Draw enemy count
        draw_text(f"Enemies: {len(enemies)}", WIDTH - 200, 35, font_small)

        # Draw shop
        shop.draw(player)

        # Draw game over screen
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            draw_text("GAME OVER", WIDTH // 2 - 100, HEIGHT // 2 - 100, font_large, (255, 0, 0))
            draw_text(f"Wave Reached: {wave_number}", WIDTH // 2 - 100, HEIGHT // 2 - 20, font_medium, WHITE)
            draw_text(f"Total Gold Earned: {player.currency}", WIDTH // 2 - 150, HEIGHT // 2 + 20, font_medium, GOLD_COLOR)
            draw_text("Press R to Restart", WIDTH // 2 - 100, HEIGHT // 2 + 80, font_medium, WHITE)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()

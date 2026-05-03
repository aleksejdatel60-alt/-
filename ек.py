import pygame
import random

# --- НАЛАШТУВАННЯ ---
WIDTH = 800
HEIGHT = 600
FPS = 60

# Кольори
RED_DUST = (255, 64, 64)
SKY_COLOR = (45, 20, 20)
PLATFORM_COLOR = (100, 50, 30) 
WHITE = (255, 255, 255)
GOLD = (255, 215, 0) # Колір для God Mode

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill(PLATFORM_COLOR)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Player(pygame.sprite.Sprite):
    def __init__(self, platforms):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH // 2, HEIGHT - 100)
        
        self.speed_x = 0
        self.speed_y = 0
        self.gravity = 0.8
        self.jump_power = -18
        self.platforms = platforms 
        
        # Секретні змінні
        self.god_mode = False

    def update(self):
        # Гравітація
        self.speed_y += self.gravity
        self.rect.y += self.speed_y
        
        # Перевірка зіткнень (тільки коли падаємо вниз)
        if self.speed_y > 0:
            hits = pygame.sprite.spritecollide(self, self.platforms, False)
            if hits:
                if self.rect.bottom < hits[0].rect.bottom + 20:
                    self.rect.bottom = hits[0].rect.top
                    self.speed_y = 0

        # Керування X
        self.speed_x = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.speed_x = -8
        if keys[pygame.K_RIGHT]:
            self.speed_x = 8
        
        # --- СЕКРЕТНА ФУНКЦІЯ: JETPACK ---
        if keys[pygame.K_j]:
            self.speed_y = -10
            
        self.rect.x += self.speed_x

        # Обмеження екрану по боках
        if self.rect.left < 0: self.rect.left = 0
        if self.rect.right > WIDTH: self.rect.right = WIDTH

    def jump(self):
        self.rect.y += 1
        hits = pygame.sprite.spritecollide(self, self.platforms, False)
        self.rect.y -= 1
        
        if hits or self.rect.bottom >= HEIGHT - 20:
            self.speed_y = self.jump_power

    # --- СЕКРЕТНІ МЕТОДИ ---
    def toggle_god_mode(self):
        self.god_mode = not self.god_mode
        self.image.fill(GOLD if self.god_mode else WHITE)

    def secret_teleport(self):
        self.rect.y -= 300
        self.speed_y = 0

# --- ІНІЦІАЛІЗАЦІЯ ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mars Infinite Climb: Secret Edition")
clock = pygame.time.Clock()

all_sprites = pygame.sprite.Group()
platforms = pygame.sprite.Group()

# Створюємо початкові платформи
for i in range(6):
    p = Platform(random.randint(0, WIDTH-150), HEIGHT - (i * 120) - 100, 150, 20)
    platforms.add(p)
    all_sprites.add(p)

player = Player(platforms)
all_sprites.add(player)

score = 0
font = pygame.font.SysFont("Arial", 24)

# --- ОСНОВНИЙ ЦИКЛ ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            # Звичайний стрибок
            if event.key in [pygame.K_SPACE, pygame.K_UP]:
                player.jump()
            
            # --- ОБРОБКА ЧІТ-КОДІВ ---
            if event.key == pygame.K_g: # G - God Mode
                player.toggle_god_mode()
            
            if event.key == pygame.K_t: # T - Teleport
                player.secret_teleport()
                
            if event.key == pygame.K_r: # R - Зміна гравітації
                player.gravity = 0.2 if player.gravity == 0.8 else 0.8

    all_sprites.update()

    # --- МЕХАНІКА КАМЕРИ ---
    if player.rect.top <= HEIGHT // 3:
        shift = abs(player.speed_y)
        player.rect.y += shift
        for plat in platforms:
            plat.rect.y += shift
            if plat.rect.top >= HEIGHT:
                plat.kill()
                score += 10

    # --- ГЕНЕРАЦІЯ НОВИХ ПЛАТФОРМ ---
    while len(platforms) < 7:
        highest_plat = min(platforms.sprites(), key=lambda p: p.rect.y)
        new_w = random.randint(100, 180)
        new_x = random.randint(0, WIDTH - new_w)
        new_y = highest_plat.rect.y - random.randint(110, 150)
        
        new_p = Platform(new_x, new_y, new_w, 20)
        platforms.add(new_p)
        all_sprites.add(new_p)

    # --- ПЕРЕВІРКА ПРОГРАШУ / GOD MODE ---
    if player.rect.top > HEIGHT:
        if player.god_mode:
            player.rect.center = (WIDTH // 2, HEIGHT // 2)
            player.speed_y = 0
        else:
            running = False

    # --- МАЛЮВАННЯ ---
    screen.fill(SKY_COLOR)
    
    # Поверхня Марса (тільки внизу)
    if player.rect.bottom < HEIGHT + 500:
        pygame.draw.rect(screen, RED_DUST, (0, HEIGHT - 20, WIDTH, 1000))

    all_sprites.draw(screen)

    # Вивід очок та статусів
    score_text = font.render(f"Distance: {score}m", True, WHITE)
    screen.blit(score_text, (10, 10))
    
    if player.god_mode:
        cheat_text = font.render("GOD MODE ACTIVE", True, GOLD)
        screen.blit(cheat_text, (10, 40))

    pygame.display.flip()
    clock.tick(FPS)

print(f"Гра закінчена! Твій результат: {score}")
pygame.quit()
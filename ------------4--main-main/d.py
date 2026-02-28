import pygame
from random import randint
pygame.init()

WIDTH, HEIGHT = 800, 600
FPS = 60
TILE = 32

window = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

fontUI = pygame.font.Font(None, 30)
fontMenu = pygame.font.Font(None, 48)

# --- завантаження зображень ---
imgBrick = pygame.image.load('block_brick.png')
imgTanks = [
    pygame.image.load('tank1.png'),
    pygame.image.load('tank2.png'),
    pygame.image.load('tank3.png'),
    pygame.image.load('tank4.png'),
    pygame.image.load('tank5.png'),
    pygame.image.load('tank6.png'),
    pygame.image.load('tank7.png'),
    pygame.image.load('tank8.png'),
]
imgBangs = [
    pygame.image.load('bang1.png'),
    pygame.image.load('bang2.png'),
    pygame.image.load('bang3.png'),
]
imgBonuses = [
    pygame.image.load('bonus_star.png'),
    pygame.image.load('bonus_tank.png'),
]

DIRECTS = [[0, -1], [1, 0], [0, 1], [-1, 0]]

MOVE_SPEED =    [1, 2, 2, 1, 2, 3, 3, 2]
BULLET_SPEED =  [4, 5, 6, 5, 5, 5, 6, 7]
BULLET_DAMAGE = [1, 1, 2, 3, 2, 2, 3, 4]
SHOT_DELAY =    [60, 50, 30, 40, 30, 25, 25, 30]

# --- Button class для меню та екранів ---
class Button:
    def __init__(self, rect, text, color, text_color='white'):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover = False

    def draw(self, surf):
        col = tuple(min(255, c + 30) for c in self.color) if self.hover else self.color
        pygame.draw.rect(surf, col, self.rect, border_radius=8)
        txt = fontMenu.render(self.text, True, self.text_color)
        txt_rect = txt.get_rect(center=self.rect.center)
        surf.blit(txt, txt_rect)

    def update(self, mouse_pos):
        self.hover = self.rect.collidepoint(mouse_pos)

    def clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

# --- Ігрові класи ---
class UI:
    def __init__(self):
        pass

    def update(self):
        pass

    def draw(self):
        i = 0
        for obj in objects:
            if getattr(obj, 'type', None) == 'tank':
                pygame.draw.rect(window, obj.color, (5 + i * 70, 5, 22, 22))

                text = fontUI.render(str(obj.rank), 1, 'black')
                rect = text.get_rect(center = (5 + i * 70 + 11, 5 + 11))
                window.blit(text, rect)

                text = fontUI.render(str(obj.hp), 1, obj.color)
                rect = text.get_rect(center = (5 + i * 70 + 32, 5 + 11))
                window.blit(text, rect)
                i += 1
                

class Tank:
    def __init__(self, color, px, py, direct, keyList):
        objects.append(self)
        self.type = 'tank'

        self.color = color
        self.rect = pygame.Rect(px, py, TILE, TILE)
        self.direct = direct
        self.hp = 5
        self.shotTimer = 0

        self.moveSpeed = 2
        self.shotDelay = 60
        self.bulletSpeed = 5
        self.bulletDamage = 1

        self.keyLEFT = keyList[0]
        self.keyRIGHT = keyList[1]
        self.keyUP = keyList[2]
        self.keyDOWN = keyList[3]
        self.keySHOT = keyList[4]

        self.rank = 0
        self.image = pygame.transform.rotate(imgTanks[self.rank], -self.direct * 90)
        self.rect = self.image.get_rect(center = self.rect.center)

    def update(self):
        # оновлення зображення та параметрів за рангом
        self.image = pygame.transform.rotate(imgTanks[self.rank], -self.direct * 90)
        self.image = pygame.transform.scale(self.image, (self.image.get_width() - 5, self.image.get_height() - 5))
        self.rect = self.image.get_rect(center = self.rect.center)

        self.moveSpeed = MOVE_SPEED[self.rank]
        self.shotDelay = SHOT_DELAY[self.rank]
        self.bulletSpeed = BULLET_SPEED[self.rank]
        self.bulletDamage = BULLET_DAMAGE[self.rank]
        
        oldX, oldY = self.rect.topleft
        if keys[self.keyLEFT]:
            self.rect.x -= self.moveSpeed
            self.direct = 3
        elif keys[self.keyRIGHT]:
            self.rect.x += self.moveSpeed
            self.direct = 1
        elif keys[self.keyUP]:
            self.rect.y -= self.moveSpeed
            self.direct = 0
        elif keys[self.keyDOWN]:
            self.rect.y += self.moveSpeed
            self.direct = 2

        # відкат при зіткненні з блоком
        for obj in objects:
            if obj != self and getattr(obj, 'type', None) == 'block' and self.rect.colliderect(obj.rect):
                self.rect.topleft = oldX, oldY
                break

        # обмеження межами вікна (щоб танк не виїжджав за карту)
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        # стрілянина
        if keys[self.keySHOT] and self.shotTimer == 0:
            dx = DIRECTS[self.direct][0] * self.bulletSpeed
            dy = DIRECTS[self.direct][1] * self.bulletSpeed
            Bullet(self, self.rect.centerx, self.rect.centery, dx, dy, self.bulletDamage)
            self.shotTimer = self.shotDelay

        if self.shotTimer > 0: self.shotTimer -= 1

    def draw(self):
        window.blit(self.image, self.rect)

    def damage(self, value):
        self.hp -= value
        if self.hp <= 0:
            if self in objects: objects.remove(self)
            print(self.color, 'dead')

class Bullet:
    def __init__(self, parent, px, py, dx, dy, damage):
        bullets.append(self)
        self.parent = parent
        self.px, self.py = px, py
        self.dx, self.dy = dx, dy
        self.damage = damage

    def update(self):
        self.px += self.dx
        self.py += self.dy

        if self.px < 0 or self.px > WIDTH or self.py < 0 or self.py > HEIGHT:
            if self in bullets: bullets.remove(self)
        else:
            for obj in objects:
                if obj != self.parent and getattr(obj, 'type', None) not in ('bang', 'bonus'):
                    if obj.rect.collidepoint(self.px, self.py):
                        obj.damage(self.damage)
                        if self in bullets: bullets.remove(self)
                        Bang(self.px, self.py)
                        break

    def draw(self):
        pygame.draw.circle(window, 'yellow', (int(self.px), int(self.py)), 2)


class Bang:
    def __init__(self, px, py):
        objects.append(self)
        self.type = 'bang'

        self.px, self.py = px, py
        self.frame = 0

    def update(self):
        self.frame += 0.2
        if self.frame >= 3:
            if self in objects: objects.remove(self)

    def draw(self):
        image = imgBangs[int(self.frame)]
        rect = image.get_rect(center = (self.px, self.py))
        window.blit(image, rect)
    
class Block:
    def __init__(self, px, py, size):
        objects.append(self)
        self.type = 'block'

        self.rect = pygame.Rect(px, py, size, size)
        self.hp = 1

    def update(self):
        pass

    def draw(self):
        window.blit(imgBrick, self.rect)

    def damage(self, value):
        self.hp -= value
        if self.hp <= 0:
            if self in objects: objects.remove(self)

class Bonus:
    def __init__(self, px, py, bonusNum):
        objects.append(self)
        self.type = 'bonus'

        self.image = imgBonuses[bonusNum]
        self.rect = self.image.get_rect(center = (px, py))

        self.timer = 600
        self.bonusNum = bonusNum

    def update(self):
        if self.timer > 0:
            self.timer -= 1
        else:
            if self in objects: objects.remove(self)

        for obj in objects:
            if getattr(obj, 'type', None) == 'tank' and self.rect.colliderect(obj.rect):
                if self.bonusNum == 0:
                    if obj.rank < len(imgTanks) - 1:
                        obj.rank += 1
                        if self in objects: objects.remove(self)
                        break
                elif self.bonusNum == 1:
                    obj.hp += 1
                    if self in objects: objects.remove(self)
                    break

    def draw(self):
        if self.timer % 30 < 15:
            window.blit(self.image, self.rect)

# --- глобальні списки і UI ---
bullets = []
objects = []
ui = UI()

# --- кнопки меню та екранів ---
btn_play = Button((WIDTH//2 - 120, HEIGHT//2 - 40, 240, 60), "Грати", (30, 144, 255))
btn_quit = Button((WIDTH//2 - 120, HEIGHT//2 + 40, 240, 60), "Вийти", (220, 20, 60))

btn_victory_play = Button((WIDTH//2 - 220, HEIGHT//2 + 20, 217, 60), "Грати знову", (30, 144, 255))
btn_victory_menu = Button((WIDTH//2 + 30, HEIGHT//2 + 20, 150, 60), "В меню", (220, 20, 60))

# --- стан гри і допоміжні змінні ---
state = 'menu'  # 'menu', 'play', 'victory'
bonusTimer = 180
winner_text = ""

# --- функція старту/перезапуску гри ---
def start_game():
    global bullets, objects, bonusTimer, winner_text
    bullets = []
    objects = []
    winner_text = ""
    # створюємо танки
    Tank('blue', 100, 275, 0, (pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s, pygame.K_SPACE))
    Tank('red', 650, 275, 0, (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN, pygame.K_KP_ENTER))
    # створюємо блоки
    for _ in range(50):
        while True:
            x = randint(0, WIDTH // TILE - 1) * TILE
            y = randint(1, HEIGHT // TILE - 1) * TILE
            rect = pygame.Rect(x, y, TILE, TILE)
            fined = False
            for obj in objects:
                if rect.colliderect(obj.rect): fined = True
            if not fined: break
        Block(x, y, TILE)
    bonusTimer = 180

# --- головний цикл ---
play = True
while play:
    mouse_pos = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            play = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if state == 'menu':
                if btn_play.clicked(mouse_pos):
                    start_game()
                    state = 'play'
                elif btn_quit.clicked(mouse_pos):
                    play = False
            elif state == 'victory':
                if btn_victory_play.clicked(mouse_pos):
                    start_game()
                    state = 'play'
                elif btn_victory_menu.clicked(mouse_pos):
                    state = 'menu'

    keys = pygame.key.get_pressed()

    # --- меню ---
    if state == 'menu':
        btn_play.update(mouse_pos)
        btn_quit.update(mouse_pos)

        window.fill((20, 20, 20))
        title = fontMenu.render("Tanks", True, 'white')
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 120))
        window.blit(title, title_rect)

        btn_play.draw(window)
        btn_quit.draw(window)

    # --- ігровий стан ---
    elif state == 'play':
        # перевірка на перемогу: лишився один або нуль танків
        tank_list = [o for o in objects if getattr(o, 'type', None) == 'tank']
        if len(tank_list) == 1:
            winner = tank_list[0]
            winner_text = f"Переміг гравець: {winner.color}"
            state = 'victory'
        elif len(tank_list) == 0:
            winner_text = "Нічия"
            state = 'victory'
        else:
            # звичайна ігрова логіка
            if bonusTimer > 0:
                bonusTimer -= 1
            else:
                Bonus(randint(50, WIDTH - 50), randint(50, HEIGHT - 50), randint(0, len(imgBonuses) - 1))
                bonusTimer = randint(120, 240)
            
            for bullet in bullets[:]:
                bullet.update()
            for obj in objects[:]:
                obj.update()
            ui.update()

            window.fill('black')
            for bullet in bullets:
                bullet.draw()
            for obj in objects:
                obj.draw()
            ui.draw()

    # --- екран перемоги ---
    elif state == 'victory':
        btn_victory_play.update(mouse_pos)
        btn_victory_menu.update(mouse_pos)

        window.fill((10, 10, 40))
        title = fontMenu.render("Перемога!", True, 'gold')
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 80))
        window.blit(title, title_rect)

        sub = fontUI.render(winner_text, True, 'white')
        sub_rect = sub.get_rect(center=(WIDTH//2, HEIGHT//2 - 20))
        window.blit(sub, sub_rect)

        btn_victory_play.draw(window)
        btn_victory_menu.draw(window)

    pygame.display.update()
    clock.tick(FPS)

pygame.quit()

import pygame
import cv2
import mediapipe as mp
import random

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Head Control Space Shooter")
clock = pygame.time.Clock()

# COLORS
BLACK = (0, 5, 24)
CYAN = (0, 230, 255)
ORANGE = (255, 170, 34)
RED = (255, 68, 102)
BOSS_RED = (187, 32, 64)
BULLET_RED = (255, 34, 34)
POWER_BLUE = (80, 180, 255)
HEAL_GREEN = (60, 255, 80)
GREEN = (40, 220, 90)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 80)
DARK_RED = (120, 0, 20)

# MediaPipe
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)
cap = cv2.VideoCapture(0)

# Fonts
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 64)
warning_big_font = pygame.font.SysFont(None, 90)
warning_small_font = pygame.font.SysFont(None, 30)

# Global game variables
player_x = 0
player_y = 0
player_w = 0
player_h = 0
player_hp = 0

bullets = []
enemies = []
enemy_bullets = []
stars = []
power_ups = []
heal_drops = []
boss_list = []

score = 0
spawn_timer = 0
boss_spawn_interval = 100
next_boss_score = 100
game_over = False
shoot_cooldown = 6
base_shoot_cd = 6
multi_shot = 1
multi_timer = 0
game_speed = 1.0
max_game_speed = 3.0

boss_warning_active = False
boss_warning_timer = 140
boss_warning_message_mode = 0


def reset_game():
    global player_x, player_y, player_w, player_h, player_hp
    global bullets, enemies, enemy_bullets, stars, power_ups, heal_drops, boss_list
    global score, spawn_timer, game_over, shoot_cooldown
    global multi_shot, multi_timer, game_speed, next_boss_score
    global boss_warning_active, boss_warning_timer, boss_warning_message_mode

    player_x = WIDTH // 2
    player_y = HEIGHT - 80
    player_w = 42
    player_h = 52
    player_hp = 100

    bullets = []
    enemies = []
    enemy_bullets = []
    power_ups = []
    heal_drops = []
    stars = []
    boss_list = []

    score = 0
    spawn_timer = 0
    game_over = False
    shoot_cooldown = 6
    multi_shot = 1
    multi_timer = 0
    game_speed = 1.0
    next_boss_score = 100

    boss_warning_active = False
    boss_warning_timer = 0
    boss_warning_message_mode = 0

    for _ in range(150):
        stars.append({
            "x": random.randint(0, WIDTH),
            "y": random.randint(0, HEIGHT),
            "size": round(random.uniform(0.4, 2.4), 1),
            "speed": random.uniform(0.2, 2.4)
        })


def draw_player(x, y):
    points = [
        (x, y - player_h // 2),
        (x - player_w // 2, y + player_h // 2),
        (x + player_w // 2, y + player_h // 2)
    ]
    pygame.draw.polygon(screen, CYAN, points)

    flame_len = random.randint(12, 22)
    flame_points = [
        (x - 14, y + player_h // 2),
        (x, y + player_h // 2 + flame_len),
        (x + 14, y + player_h // 2)
    ]
    pygame.draw.polygon(screen, ORANGE, flame_points)

    pygame.draw.circle(screen, WHITE, (x, y - 5), 4)


def draw_enemy(e):
    pts = [
        (e["x"], e["y"] + e["h"] // 2),
        (e["x"] - e["w"] // 2, e["y"] - e["h"] // 2),
        (e["x"] + e["w"] // 2, e["y"] - e["h"] // 2)
    ]
    pygame.draw.polygon(screen, RED, pts)
    pygame.draw.circle(screen, YELLOW, (e["x"], e["y"] + 5), 4)
    pygame.draw.polygon(screen, (255, 120, 140), pts, 1)


def draw_single_boss(boss):
    boss_x = boss["x"]
    boss_y = boss["y"]
    boss_w = boss["w"]
    boss_h = boss["h"]

    pygame.draw.rect(screen, BOSS_RED, (boss_x - boss_w // 2, boss_y - boss_h // 2, boss_w, boss_h))
    pygame.draw.rect(screen, (90, 10, 30), (boss_x - boss_w // 2 + 10, boss_y - boss_h // 2 + 10, boss_w - 20, boss_h - 20))
    pygame.draw.rect(screen, (255, 80, 110), (boss_x - boss_w // 2, boss_y - boss_h // 2, boss_w, boss_h), 3)

    eye_center_y = boss_y - 12
    pygame.draw.circle(screen, YELLOW, (boss_x - 22, eye_center_y), 14)
    pygame.draw.circle(screen, YELLOW, (boss_x + 22, eye_center_y), 14)
    pygame.draw.circle(screen, RED, (boss_x - 22, eye_center_y), 7)
    pygame.draw.circle(screen, RED, (boss_x + 22, eye_center_y), 7)

    pygame.draw.circle(screen, BLACK, (boss_x - 22, eye_center_y), 17, 4)
    pygame.draw.circle(screen, BLACK, (boss_x + 22, eye_center_y), 17, 4)
    pygame.draw.line(screen, BLACK, (boss_x - 5, eye_center_y), (boss_x + 5, eye_center_y), 4)
    pygame.draw.circle(screen, WHITE, (boss_x - 27, eye_center_y - 5), 4)
    pygame.draw.circle(screen, WHITE, (boss_x + 17, eye_center_y - 5), 4)

    pygame.draw.line(screen, BLACK, (boss_x - 35, eye_center_y - 24), (boss_x - 9, eye_center_y - 18), 4)
    pygame.draw.line(screen, BLACK, (boss_x + 9, eye_center_y - 18), (boss_x + 35, eye_center_y - 24), 4)

    pygame.draw.rect(screen, BLACK, (boss_x - 25, boss_y + 18, 50, 8))
    pygame.draw.line(screen, WHITE, (boss_x - 20, boss_y + 22), (boss_x - 8, boss_y + 22), 3)
    pygame.draw.line(screen, WHITE, (boss_x + 8, boss_y + 22), (boss_x + 20, boss_y + 22), 3)

    bar_width = boss_w
    bar_height = 8
    hp_ratio = max(0, boss["hp"] / boss["max_hp"])
    pygame.draw.rect(screen, (60, 60, 60), (boss_x - bar_width // 2, boss_y - boss_h // 2 - 16, bar_width, bar_height))
    pygame.draw.rect(screen, RED, (boss_x - bar_width // 2, boss_y - boss_h // 2 - 16, int(bar_width * hp_ratio), bar_height))


def spawn_enemy():
    ex = random.randint(50, WIDTH - 50)
    enemies.append({
        "x": ex,
        "y": -45,
        "w": 38,
        "h": 46,
        "speed": 2 * game_speed,
        "shoot_cd": random.randint(25, 90)
    })


def spawn_new_boss():
    offset = random.choice([-120, 120])
    boss = {
        "x": WIDTH // 2 + offset,
        "y": 90,
        "w": 130,
        "h": 95,
        "hp": 100,
        "max_hp": 100,
        "shoot_timer": 0,
        "dir": random.choice([-1, 1])
    }
    boss_list.append(boss)


def spawn_powerup():
    px = random.randint(60, WIDTH - 60)
    fire_options = [3, 4, 5, 6]
    power_ups.append({
        "x": px,
        "y": -20,
        "radius": 14,
        "speed": 2.4 * game_speed,
        "fire_count": random.choice(fire_options)
    })


def spawn_heal_drop():
    hx = random.randint(60, WIDTH - 60)
    heal_drops.append({
        "x": hx,
        "y": -20,
        "radius":14,
        "speed":2.2 * game_speed,
        "heal_amount":25
    })


def fire_bullet(px, py):
    offset_list = []
    if multi_shot == 1:
        offset_list = [0]
    elif multi_shot == 2:
        offset_list = [-12, 12]
    elif multi_shot == 3:
        offset_list = [-20, 0, 20]
    elif multi_shot == 4:
        offset_list = [-28, -10, 10, 28]
    elif multi_shot == 5:
        offset_list = [-32, -16, 0, 16, 32]
    elif multi_shot >= 6:
        offset_list = [-36, -22, -8, 8, 22, 36]

    for off in offset_list:
        bullets.append({"x": px + off, "y": py - player_h // 2})


def collision(ax, ay, aw, ah, bx, by, bw, bh):
    return (ax - aw // 2 < bx + bw // 2 and
            ax + aw // 2 > bx - bw // 2 and
            ay - ah // 2 < by + bh // 2 and
            ay + ah // 2 > by - bh // 2)


def circle_rect_collision(cx, cy, cr, rx, ry, rw, rh):
    closest_x = max(rx - rw // 2, min(cx, rx + rw // 2))
    closest_y = max(ry - rh // 2, min(cy, ry + rh // 2))
    dx = cx - closest_x
    dy = cy - closest_y
    return (dx * dx + dy * dy) < (cr * cr)


reset_game()

# Main game loop
while True:
    screen.fill(BLACK)
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            cv2.destroyAllWindows()
            pygame.quit()
            exit()

        if event.type == pygame.KEYDOWN:
            if game_over:
                if event.key == pygame.K_r:
                    reset_game()
            else:
                if event.key == pygame.K_SPACE and shoot_cooldown <= 0:
                    fire_bullet(player_x, player_y)
                    shoot_cooldown = base_shoot_cd

    if not game_over:
        game_speed = min(max_game_speed, 1.0 + score / 400)

        if multi_timer > 0:
            multi_timer -= 1
        else:
            multi_shot = 1

        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = face_mesh.process(rgb)
            if result.multi_face_landmarks:
                for face in result.multi_face_landmarks:
                    nose = face.landmark[1]
                    target_x = nose.x * WIDTH
                    player_x = max(30, min(WIDTH - 30, target_x))

        shoot_cooldown -= 1
        if shoot_cooldown <= 0:
            fire_bullet(player_x, player_y)
            shoot_cooldown = base_shoot_cd

        for s in stars:
            alpha = int(120 + s["size"] * 60)
            alpha = max(0, min(255, alpha))
            color = (alpha, alpha, alpha)
            radius = max(1, int(s["size"]))
            pygame.draw.circle(screen, color, (int(s["x"]), int(s["y"])), radius)
            s["y"] += s["speed"] * game_speed
            if s["y"] > HEIGHT:
                s["y"] = 0
                s["x"] = random.randint(0, WIDTH)

        spawn_timer += 1
        if spawn_timer > 50 / game_speed:
            spawn_enemy()
            roll = random.random()
            if roll < 0.12:
                spawn_powerup()
            elif roll < 0.22:
                spawn_heal_drop()
            spawn_timer = 0

        if score >= next_boss_score and not boss_warning_active:
            boss_warning_active = True
            boss_warning_timer = 140
            if len(boss_list) == 0:
                boss_warning_message_mode = 1
            else:
                boss_warning_message_mode = 2
            next_boss_score += boss_spawn_interval

        if boss_warning_active:
            boss_warning_timer -= 1
            if boss_warning_timer <= 0:
                boss_warning_active = False
                spawn_new_boss()

        for b in bullets[:]:
            b["y"] -= 13
            pygame.draw.rect(screen, CYAN, (b["x"] - 2, b["y"] - 9, 4, 15))
            pygame.draw.rect(screen, WHITE, (b["x"] - 1, b["y"] - 7, 2, 5))
            if b["y"] < -10:
                bullets.remove(b)

        for e in enemies[:]:
            e["y"] += e["speed"]
            draw_enemy(e)
            e["shoot_cd"] -= 1

            if e["shoot_cd"] <= 0:
                enemy_bullets.append({
                    "x": e["x"],
                    "y": e["y"] + e["h"] // 2,
                    "speed": 4.6 * game_speed
                })
                e["shoot_cd"] = random.randint(25, 90)

            if collision(player_x, player_y, player_w, player_h, e["x"], e["y"], e["w"], e["h"]):
                player_hp -= 15
                enemies.remove(e)
                if player_hp <= 0:
                    game_over = True

            if e["y"] > HEIGHT + 30:
                enemies.remove(e)

        for boss in boss_list[:]:
            boss["x"] += 2.1 * boss["dir"] * game_speed
            if boss["x"] < 80 or boss["x"] > WIDTH - 80:
                boss["dir"] *= -1
            draw_single_boss(boss)
            boss["shoot_timer"] += 1
            # Boss fire delay +30% slower (old min=10 → new min=13)
            fire_rate = max(13, 32.5 / game_speed)
            if boss["shoot_timer"] >= fire_rate:
                enemy_bullets.append({"x": boss["x"] - 50, "y": boss["y"] + boss["h"] // 2, "speed": 4 * game_speed})
                enemy_bullets.append({"x": boss["x"] - 25, "y": boss["y"] + boss["h"] // 2, "speed": 4.2 * game_speed})
                enemy_bullets.append({"x": boss["x"], "y": boss["y"] + boss["h"] // 2, "speed": 4.4 * game_speed})
                enemy_bullets.append({"x": boss["x"] + 25, "y": boss["y"] + boss["h"] // 2, "speed": 4.2 * game_speed})
                enemy_bullets.append({"x": boss["x"] + 50, "y": boss["y"] + boss["h"] // 2, "speed": 4 * game_speed})
                boss["shoot_timer"] = 0

        for eb in enemy_bullets[:]:
            eb["y"] += eb["speed"]
            pygame.draw.circle(screen, BULLET_RED, (int(eb["x"]), int(eb["y"])), 4)
            pygame.draw.circle(screen, YELLOW, (int(eb["x"]), int(eb["y"])), 2)
            if eb["y"] > HEIGHT:
                enemy_bullets.remove(eb)

        for pu in power_ups[:]:
            pu["y"] += pu["speed"]
            pygame.draw.circle(screen, POWER_BLUE, (int(pu["x"]), int(pu["y"])), pu["radius"], 3)
            pygame.draw.circle(screen, GREEN, (int(pu["x"]), int(pu["y"])), pu["radius"] - 5)
            pu_text = font.render(str(pu["fire_count"]), True, WHITE)
            screen.blit(pu_text, (pu["x"] - pu_text.get_width() // 2, pu["y"] - pu_text.get_height() // 2))

            if circle_rect_collision(pu["x"], pu["y"], pu["radius"], player_x, player_y, player_w, player_h):
                multi_shot = pu["fire_count"]
                multi_timer = 400
                power_ups.remove(pu)

            if pu["y"] > HEIGHT:
                power_ups.remove(pu)

        # Heal drops render & collect
        for heal in heal_drops[:]:
            heal["y"] += heal["speed"]
            pygame.draw.circle(screen, HEAL_GREEN, (int(heal["x"]), int(heal["y"])), heal["radius"],3)
            pygame.draw.circle(screen, WHITE, (int(heal["x"]), int(heal["y"])), heal["radius"] -5)
            heal_text = font.render("+HP",True,RED)
            screen.blit(heal_text,(heal["x"] - heal_text.get_width()//2, heal["y"] - heal_text.get_height()//2))

            if circle_rect_collision(heal["x"], heal["y"], heal["radius"], player_x, player_y, player_w, player_h):
                player_hp = min(100, player_hp + heal["heal_amount"])
                heal_drops.remove(heal)
            if heal["y"] > HEIGHT:
                heal_drops.remove(heal)

        for b in bullets[:]:
            hit_flag = False
            for e in enemies[:]:
                if collision(b["x"], b["y"], 4, 15, e["x"], e["y"], e["w"], e["h"]):
                    enemies.remove(e)
                    bullets.remove(b)
                    score += 10
                    hit_flag = True
                    break
            if hit_flag:
                continue
            for boss in boss_list[:]:
                if collision(b["x"], b["y"], 4, 15, boss["x"], boss["y"], boss["w"], boss["h"]):
                    bullets.remove(b)
                    boss["hp"] -= 1
                    if boss["hp"] <= 0:
                        boss_list.remove(boss)
                        score += 300
                    break

        for eb in enemy_bullets[:]:
            if collision(eb["x"], eb["y"], 8, 8, player_x, player_y, player_w, player_h):
                enemy_bullets.remove(eb)
                player_hp -= 5
                if player_hp <= 0:
                    game_over = True

        draw_player(player_x, player_y)

        score_text = font.render(f"SCORE: {score}", True, CYAN)
        hp_text = font.render(f"HP: {player_hp}", True, CYAN)
        boss_count_text = font.render(f"BOSS COUNT: {len(boss_list)}", True, CYAN)
        power_text = font.render(f"SHOTS: x{multi_shot}", True, GREEN)
        speed_text = font.render(f"SPEED: {round(game_speed,1)}x", True, ORANGE)

        screen.blit(score_text, (10, 10))
        screen.blit(hp_text, (130, 10))
        screen.blit(boss_count_text, (240, 10))
        screen.blit(power_text, (380, 10))
        screen.blit(speed_text, (510, 10))

        if boss_warning_active:
            warning_bg = pygame.Surface((WIDTH, HEIGHT))
            warning_bg.set_alpha(140)
            warning_bg.fill(DARK_RED)
            screen.blit(warning_bg, (0, 0))
            big_aqk = warning_big_font.render("AQK", True, YELLOW)
            if boss_warning_message_mode == 1:
                line1 = warning_small_font.render("The developer of this game", True, WHITE)
                line2 = warning_small_font.render("has found you and he is coming for you!", True, WHITE)
                screen.blit(big_aqk, (WIDTH // 2 - big_aqk.get_width() // 2, HEIGHT // 2 - 110))
                screen.blit(line1, (WIDTH // 2 - line1.get_width() // 2, HEIGHT // 2 - 20))
                screen.blit(line2, (WIDTH // 2 - line2.get_width() // 2, HEIGHT // 2 + 20))
            elif boss_warning_message_mode == 2:
                line_mid = warning_small_font.render("You think you can win huh?", True, RED)
                screen.blit(big_aqk, (WIDTH // 2 - big_aqk.get_width() // 2, HEIGHT // 2 - 110))
                screen.blit(line_mid, (WIDTH // 2 - line_mid.get_width() // 2, HEIGHT // 2))

    else:
        gameover_text = big_font.render("GAME OVER", True, RED)
        final_score_text = font.render(f"Final Score: {score}", True, WHITE)
        restart_text = font.render("Press R to Restart", True, GREEN)

        screen.blit(gameover_text, (WIDTH // 2 - gameover_text.get_width() // 2, 180))
        screen.blit(final_score_text, (WIDTH // 2 - final_score_text.get_width() // 2, 280))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 340))

    pygame.display.flip()

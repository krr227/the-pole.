import pygame, math, sys, time, os

pygame.init()
try:
    pygame.mixer.init()
except:
    pass

# ----------------------------------
# 기본 설정
# ----------------------------------
WIDTH, HEIGHT = 960, 540
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("THE POLE")
clock = pygame.time.Clock()
pygame.mouse.set_visible(False)
pygame.event.set_grab(True)

# ----------------------------------
# 안전 자산 로더
# ----------------------------------
def safe_load_image(path, size=None):
    try:
        img = pygame.image.load(path).convert_alpha()
        if size: img = pygame.transform.scale(img, size)
        return img
    except:
        surf = pygame.Surface(size if size else (64, 64))
        surf.fill((120, 120, 120))
        return surf

def safe_load_sound(path):
    try:
        snd = pygame.mixer.Sound(path)
        return snd
    except:
        return None

# ----------------------------------
# 리소스 로드 (없으면 플레이스홀더)
# ----------------------------------
sky_img = safe_load_image("sky.jpg", (WIDTH, HEIGHT//2))
floor_img = safe_load_image("floor.jpg", (WIDTH, HEIGHT//2))
pole_img = safe_load_image("pole.png", (128, 256))
spongebob_img = safe_load_image("spongebob.jpg", (WIDTH, HEIGHT))
wind_snd = safe_load_sound("wind.wav")

if wind_snd:
    try:
        wind_snd.play(loops=-1)
    except:
        pass

# ----------------------------------
# 플레이어
# ----------------------------------
player_x, player_y = 0.0, 0.0
player_angle = 0.0
move_speed = 0.05
rot_speed = 0.04

# ----------------------------------
# 기둥
# ----------------------------------
pole_pos = (3.0, 3.0)
FOV = math.pi / 3
HALF_FOV = FOV / 2
NUM_RAYS = 120
MAX_DEPTH = 20
DELTA_ANGLE = FOV / NUM_RAYS
DIST = NUM_RAYS / (2 * math.tan(HALF_FOV))
PROJ_COEFF = DIST * 100
SCALE = WIDTH // NUM_RAYS

# ----------------------------------
# 이스터에그
# ----------------------------------
spongebob_active = False
spongebob_time = 0.0

# ----------------------------------
# 함수들
# ----------------------------------
def draw_background():
    try:
        screen.blit(sky_img, (0, 0))
        screen.blit(floor_img, (0, HEIGHT//2))
    except:
        pygame.draw.rect(screen, (80, 80, 100), (0, 0, WIDTH, HEIGHT//2))
        pygame.draw.rect(screen, (60, 60, 60), (0, HEIGHT//2, WIDTH, HEIGHT//2))

def raycast():
    ox, oy = player_x, player_y
    cur_angle = player_angle - HALF_FOV
    for ray in range(NUM_RAYS):
        for depth in range(1, MAX_DEPTH * 100):
            depth /= 100.0
            target_x = ox + depth * math.cos(cur_angle)
            target_y = oy + depth * math.sin(cur_angle)
            # pole 충돌
            if abs(target_x - pole_pos[0]) < 0.2 and abs(target_y - pole_pos[1]) < 0.2:
                proj_height = PROJ_COEFF / (depth + 0.0001)
                shade = 255 / (1 + depth ** 2 * 0.1)
                color = (shade, shade, shade)
                wall_col = pygame.Surface((SCALE, proj_height))
                wall_col.fill(color)
                y1 = HEIGHT // 2 - proj_height // 2
                screen.blit(wall_col, (ray * SCALE, y1))
                break
        cur_angle += DELTA_ANGLE

def handle_input():
    global player_x, player_y, player_angle, spongebob_active, spongebob_time
    keys = pygame.key.get_pressed()
    mx, my = pygame.mouse.get_rel()

    # 회전
    player_angle += mx * 0.002
    if keys[pygame.K_LEFT]:
        player_angle -= rot_speed
    if keys[pygame.K_RIGHT]:
        player_angle += rot_speed

    # 이동
    sin_a, cos_a = math.sin(player_angle), math.cos(player_angle)
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_x += cos_a * move_speed
        player_y += sin_a * move_speed
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_x -= cos_a * move_speed
        player_y -= sin_a * move_speed
    if keys[pygame.K_a]:
        player_x += sin_a * move_speed
        player_y -= cos_a * move_speed
    if keys[pygame.K_d]:
        player_x -= sin_a * move_speed
        player_y += cos_a * move_speed

    # 이스터에그 (ALT)
    if keys[pygame.K_LALT] or keys[pygame.K_RALT]:
        spongebob_active = True
        spongebob_time = time.time()

# ----------------------------------
# 루프
# ----------------------------------
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    draw_background()
    handle_input()
    raycast()

    # SpongeBob 화면 덮기
    if spongebob_active:
        screen.blit(spongebob_img, (0, 0))
        if time.time() - spongebob_time > 3:
            spongebob_active = False

    pygame.display.flip()
    clock.tick(60)

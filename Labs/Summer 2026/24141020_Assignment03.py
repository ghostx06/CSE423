from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# screen dimensions
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
FOV_Y = 80.0

# arena settings
GRID_LENGTH = 600
TILE_SIZE = 60
WALL_HEIGHT = 70
WALL_THICKNESS = 14

# gameplay constants
MOVE_SPEED = 12.0
ROT_SPEED = 5.0
CHEAT_ROT_SPEED = 3.5
BULLET_SPEED = 18.0
BULLET_SIZE = 10.0
ENEMY_SPEED = 0.15
NUM_ENEMIES = 5
MAX_LIVES = 5
MAX_MISSED = 10

# player and game state
player_x = 0.0
player_y = 0.0
player_angle = 0.0
base_angle = 0.0

player_lives = MAX_LIVES
score = 0
missed = 0
game_over = False

bullets = []
enemies = []

# cheat mode variables
cheat_mode = False
cheat_vision = False
cheat_cooldown = 0

# camera variables
camera_angle = 0.0
camera_height = 520.0
camera_dist = 750.0
first_person = False


# spawn enemy at a safe distance from player (>= 240 units away)
def random_spawn():
    while True:
        rx = random.uniform(-GRID_LENGTH + 60, GRID_LENGTH - 60)
        ry = random.uniform(-GRID_LENGTH + 60, GRID_LENGTH - 60)
        dx = rx - player_x
        dy = ry - player_y
        # 240^2 = 57600 to avoid spawning on top of the player
        if (dx * dx + dy * dy) >= 57600:
            return {
                'x': rx,
                'y': ry,
                'phase': random.uniform(0, 6.28)
            }


# initialize 5 enemies
def init_enemies():
    global enemies
    enemies = []
    for i in range(NUM_ENEMIES):
        enemies.append(random_spawn())


# reset all game stats to starting values
def reset_game():
    global player_x, player_y, player_angle, base_angle
    global player_lives, score, missed, game_over
    global bullets, cheat_mode, cheat_vision, cheat_cooldown
    global camera_angle, camera_height, first_person

    player_x = 0.0
    player_y = 0.0
    player_angle = 0.0
    base_angle = 0.0

    player_lives = MAX_LIVES
    score = 0
    missed = 0
    game_over = False

    bullets = []
    cheat_mode = False
    cheat_vision = False
    cheat_cooldown = 0
    first_person = False

    camera_angle = 0.0
    camera_height = 520.0

    init_enemies()
    print("Game Reset! Starting new game...")


# check if coordinate is inside arena boundary
def is_in_bounds(x, y, margin=25):
    bound = GRID_LENGTH - margin
    if -bound <= x <= bound and -bound <= y <= bound:
        return True
    return False


# fire a bullet along the current gun heading
def fire_bullet():
    if game_over:
        return
    rad = math.radians(player_angle)
    # angle 0 faces +y, angle 90 faces -x
    vx = -math.sin(rad) * BULLET_SPEED
    vy = math.cos(rad) * BULLET_SPEED
    bullets.append({
        'x': player_x,
        'y': player_y,
        'vx': vx,
        'vy': vy
    })


# draw 2d text on screen using orthographic projection
def draw_text(x, y, text_string, font=GLUT_BITMAP_HELVETICA_18, bold=False):
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    # bold text by drawing twice with 1 pixel offset
    offsets = [(0, 0), (1, 0)] if bold else [(0, 0)]
    for ox, oy in offsets:
        glRasterPos2f(x + ox, y + oy)
        for ch in text_string:
            glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)


# draw arena floor and 4 boundary walls
def draw_arena():
    # checkered floor: alternating white and lavender/purple
    grid_cells = int((GRID_LENGTH * 2) / TILE_SIZE)
    glBegin(GL_QUADS)
    for col in range(grid_cells):
        for row in range(grid_cells):
            x = -GRID_LENGTH + col * TILE_SIZE
            y = -GRID_LENGTH + row * TILE_SIZE
            if (col + row) % 2 == 0:
                glColor3f(1.0, 1.0, 1.0)          # white tile
            else:
                glColor3f(0.70, 0.50, 0.95)       # lavender / purple tile

            glVertex3f(x, y, 0.0)
            glVertex3f(x + TILE_SIZE, y, 0.0)
            glVertex3f(x + TILE_SIZE, y + TILE_SIZE, 0.0)
            glVertex3f(x, y + TILE_SIZE, 0.0)
    glEnd()

    # 4 boundary walls: North (cyan), South (white), East (green), West (blue)
    walls = [
        (0.0, GRID_LENGTH, GRID_LENGTH * 2, WALL_THICKNESS, (0.0, 1.0, 1.0)),     # North (+Y)
        (0.0, -GRID_LENGTH, GRID_LENGTH * 2, WALL_THICKNESS, (1.0, 1.0, 1.0)),    # South (-Y)
        (GRID_LENGTH, 0.0, WALL_THICKNESS, GRID_LENGTH * 2, (0.0, 1.0, 0.0)),     # East (+X)
        (-GRID_LENGTH, 0.0, WALL_THICKNESS, GRID_LENGTH * 2, (0.0, 0.0, 1.0))     # West (-X)
    ]
    for wx, wy, sx, sy, color in walls:
        glColor3f(*color)
        glPushMatrix()
        glTranslatef(wx, wy, WALL_HEIGHT / 2.0)
        glScalef(sx, sy, WALL_HEIGHT)
        glutSolidCube(1.0)
        glPopMatrix()


# draw player model using basic 3d shapes
def draw_player():
    quadric = gluNewQuadric()

    glPushMatrix()
    glTranslatef(player_x, player_y, 0.0)
    glRotatef(player_angle, 0.0, 0.0, 1.0)

    # fall backwards on death
    if game_over:
        glRotatef(90.0, 1.0, 0.0, 0.0)

    # legs (two downward cylinders)
    glColor3f(0.15, 0.16, 0.20)
    # left leg
    glPushMatrix()
    glTranslatef(-10.0, 0.0, 32.0)
    glRotatef(180.0, 1.0, 0.0, 0.0)
    gluCylinder(quadric, 7.5, 4.0, 32.0, 12, 6)
    glPopMatrix()

    # right leg
    glPushMatrix()
    glTranslatef(10.0, 0.0, 32.0)
    glRotatef(180.0, 1.0, 0.0, 0.0)
    gluCylinder(quadric, 7.5, 4.0, 32.0, 12, 6)
    glPopMatrix()

    # body (cube)
    glColor3f(0.05, 0.78, 0.82)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 52.0)
    glScalef(34.0, 22.0, 42.0)
    glutSolidCube(1.0)
    glPopMatrix()

    # chest
    glColor3f(1.0, 0.90, 0.10)
    glPushMatrix()
    glTranslatef(0.0, 10.0, 54.0)
    gluSphere(quadric, 6.0, 10, 10)
    glPopMatrix()

    # arms and shoulders
    glColor3f(0.05, 0.78, 0.82)
    # left arm
    glPushMatrix()
    glTranslatef(-22.0, 0.0, 56.0)
    gluSphere(quadric, 6.0, 10, 10)
    glRotatef(90.0, 0.0, 1.0, 0.0)
    gluCylinder(quadric, 4.5, 3.5, 16.0, 10, 4)
    glPopMatrix()

    # right shoulder
    glPushMatrix()
    glTranslatef(18.0, 0.0, 56.0)
    gluSphere(quadric, 6.0, 10, 10)
    glPopMatrix()

    # head
    glColor3f(0.12, 0.14, 0.18)
    glPushMatrix()
    glTranslatef(0.0, 0.0, 84.0)
    gluSphere(quadric, 13.5, 16, 16)
    glPopMatrix()

    # eyes
    glColor3f(1.0, 0.90, 0.10)
    glPushMatrix()
    glTranslatef(0.0, 9.5, 84.0)
    glScalef(14.0, 4.0, 4.5)
    glutSolidCube(1.0)
    glPopMatrix()

    # gun barrel pointing forward along +y
    glColor3f(0.80, 0.82, 0.88)
    glPushMatrix()
    glTranslatef(0.0, 8.0, 54.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    gluCylinder(quadric, 6.0, 2.5, 55.0, 12, 6)
    glPopMatrix()

    glPopMatrix()


# draw enemy using two pulsating spheres
def draw_enemy(e):
    quadric = gluNewQuadric()
    # pulsation using sine wave
    pulse = 1.0 + 0.18 * math.sin(e['phase'])

    glPushMatrix()
    glTranslatef(e['x'], e['y'], 0.0)

    # base sphere (large red)
    glColor3f(1.0, 0.05, 0.05)
    glPushMatrix()
    base_r = 28.0 * pulse
    glTranslatef(0.0, 0.0, base_r)
    gluSphere(quadric, base_r, 16, 16)
    glPopMatrix()

    # top head (small black)
    glColor3f(0.05, 0.05, 0.05)
    glPushMatrix()
    head_r = 16.0 * pulse
    head_z = (base_r * 2.0) + (head_r * 0.7)
    glTranslatef(0.0, 0.0, head_z)
    gluSphere(quadric, head_r, 16, 16)
    glPopMatrix()

    glPopMatrix()


# draw active bullets as cubes
def draw_bullets():
    glColor3f(1.0, 0.15, 0.20)
    for b in bullets:
        glPushMatrix()
        glTranslatef(b['x'], b['y'], 22.0)
        glutSolidCube(BULLET_SIZE)
        glPopMatrix()


# main game loop update
def animate():
    global bullets, enemies, score, missed
    global player_lives, game_over, player_angle, cheat_cooldown

    if game_over:
        return

    # cheat mode: 360 continuous rotation and auto fire
    if cheat_mode:
        player_angle = (player_angle + CHEAT_ROT_SPEED) % 360.0

        if cheat_cooldown > 0:
            cheat_cooldown -= 1
        else:
            rad = math.radians(player_angle)
            aim_x = -math.sin(rad)
            aim_y = math.cos(rad)

            for e in enemies:
                dx = e['x'] - player_x
                dy = e['y'] - player_y
                dist = math.sqrt(dx * dx + dy * dy)

                if dist > 1.0:
                    # check if enemy is in line of sight (within ~6 degrees)
                    dot = aim_x * (dx / dist) + aim_y * (dy / dist)
                    if dot > math.cos(math.radians(6.0)):
                        fire_bullet()
                        cheat_cooldown = 6
                        break

    # update bullet movement and wall collision
    new_bullets = []
    for b in bullets:
        next_x = b['x'] + b['vx']
        next_y = b['y'] + b['vy']
        if is_in_bounds(next_x, next_y, margin=10):
            b['x'] = next_x
            b['y'] = next_y
            new_bullets.append(b)
        else:
            # bullet hit the boundary wall
            missed += 1
            print(f"Bullet missed! Total missed: {missed}/{MAX_MISSED}")
            if missed >= MAX_MISSED:
                game_over = True
                print("Game Over! Too many missed bullets.")
    bullets = new_bullets

    if game_over:
        glutPostRedisplay()
        return

    # move enemies towards player and update pulse animation
    for e in enemies:
        dx = player_x - e['x']
        dy = player_y - e['y']
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 1.0:
            e['x'] += (dx / dist) * ENEMY_SPEED
            e['y'] += (dy / dist) * ENEMY_SPEED

        # advance sine wave phase for pulsation (loops every 2*pi approx 6.28)
        e['phase'] = (e['phase'] + 0.06) % 6.28

    # bullet and enemy collision check (50^2 = 2500)
    new_bullets = []
    for b in bullets:
        hit = False
        for i in range(len(enemies)):
            e = enemies[i]
            dx = b['x'] - e['x']
            dy = b['y'] - e['y']
            if (dx * dx + dy * dy) < 2500:
                score += 10
                enemies[i] = random_spawn()
                hit = True
                print(f"Enemy hit! Score: {score}")
                break

        if not hit:
            new_bullets.append(b)
    bullets = new_bullets

    # player and enemy collision check (60^2 = 3600)
    for i in range(len(enemies)):
        e = enemies[i]
        dx = e['x'] - player_x
        dy = e['y'] - player_y
        if (dx * dx + dy * dy) < 3600:
            player_lives -= 1
            print(f"Player hit! Lives remaining: {player_lives}")
            if player_lives <= 0:
                player_lives = 0
                game_over = True
                print("Game Over! You lost all lives.")
                break
            enemies[i] = random_spawn()

    glutPostRedisplay()


# camera view and perspective setup
def setup_camera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    aspect = float(WINDOW_WIDTH) / float(WINDOW_HEIGHT if WINDOW_HEIGHT > 0 else 1)
    gluPerspective(FOV_Y, aspect, 0.1, 3500.0)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        # first person: camera at player eye height looking in player heading
        cam_a = player_angle if (cheat_mode and cheat_vision) else (base_angle if cheat_mode else player_angle)
        rad = math.radians(cam_a)
        fx = -math.sin(rad)
        fy = math.cos(rad)

        eye_x = player_x + fx * 12.0
        eye_y = player_y + fy * 12.0
        eye_z = 70.0

        target_x = player_x + fx * 250.0
        target_y = player_y + fy * 250.0
        target_z = 40.0

        gluLookAt(eye_x, eye_y, eye_z, target_x, target_y, target_z, 0.0, 0.0, 1.0)
    else:
        # third person: orbiting camera looking at player
        rad = math.radians(camera_angle)
        cx = math.sin(rad) * camera_dist
        cy = -math.cos(rad) * camera_dist
        cz = camera_height

        gluLookAt(cx, cy, cz, player_x, player_y, 25.0, 0.0, 0.0, 1.0)


# keyboard input handling
def keyboard_listener(key, x, y):
    global player_x, player_y, player_angle, base_angle
    global cheat_mode, cheat_vision, first_person, cheat_cooldown

    # restart game
    if key in (b'r', b'R'):
        reset_game()
        glutPostRedisplay()
        return

    if game_over:
        return

    move_angle = base_angle if cheat_mode else player_angle

    # move forward
    if key in (b'w', b'W'):
        rad = math.radians(move_angle)
        nx = player_x - math.sin(rad) * MOVE_SPEED
        ny = player_y + math.cos(rad) * MOVE_SPEED
        if is_in_bounds(nx, ny, margin=35):
            player_x, player_y = nx, ny

    # move backward
    elif key in (b's', b'S'):
        rad = math.radians(move_angle)
        nx = player_x + math.sin(rad) * MOVE_SPEED
        ny = player_y - math.cos(rad) * MOVE_SPEED
        if is_in_bounds(nx, ny, margin=35):
            player_x, player_y = nx, ny

    # rotate gun left
    elif key in (b'a', b'A'):
        if not cheat_mode:
            player_angle = (player_angle + ROT_SPEED) % 360.0
            base_angle = player_angle

    # rotate gun right
    elif key in (b'd', b'D'):
        if not cheat_mode:
            player_angle = (player_angle - ROT_SPEED) % 360.0
            base_angle = player_angle

    # toggle cheat mode
    elif key in (b'c', b'C'):
        cheat_mode = not cheat_mode
        cheat_cooldown = 0
        if cheat_mode:
            base_angle = player_angle
        else:
            player_angle = base_angle
            cheat_vision = False
        print(f"Cheat Mode: {'ON' if cheat_mode else 'OFF'}")

    # toggle cheat vision (active only in first person cheat mode)
    elif key in (b'v', b'V'):
        if cheat_mode and first_person:
            cheat_vision = not cheat_vision
            print(f"Cheat Vision: {'ON' if cheat_vision else 'OFF'}")

    # toggle first person / third person view
    elif key in (b'f', b'F'):
        first_person = not first_person
        print(f"Camera View: {'First Person' if first_person else 'Third Person'}")

    # fire bullet with spacebar
    elif key == b' ':
        fire_bullet()

    glutPostRedisplay()


# arrow keys for camera elevation and orbit
def special_key_listener(key, x, y):
    global camera_height, camera_angle

    if key == GLUT_KEY_UP:
        camera_height = min(camera_height + 25.0, 1300.0)
    elif key == GLUT_KEY_DOWN:
        camera_height = max(camera_height - 25.0, 80.0)
    elif key == GLUT_KEY_LEFT:
        camera_angle = (camera_angle - 4.0) % 360.0
    elif key == GLUT_KEY_RIGHT:
        camera_angle = (camera_angle + 4.0) % 360.0

    glutPostRedisplay()


# mouse click handling: left click = shoot, right click = toggle camera
def mouse_listener(button, state, x, y):
    global first_person

    if state == GLUT_DOWN:
        if button == GLUT_LEFT_BUTTON:
            fire_bullet()
        elif button == GLUT_RIGHT_BUTTON:
            first_person = not first_person
            print(f"Camera View: {'First Person' if first_person else 'Third Person'}")

    glutPostRedisplay()


# window resize callback
def reshape(width, height):
    global WINDOW_WIDTH, WINDOW_HEIGHT
    if height <= 0:
        height = 1
    WINDOW_WIDTH = width
    WINDOW_HEIGHT = height
    glViewport(0, 0, width, height)


# main display callback
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glEnable(GL_DEPTH_TEST)

    setup_camera()

    draw_arena()
    draw_player()
    for e in enemies:
        draw_enemy(e)
    draw_bullets()

    # top left hud stats
    glColor3f(1.0, 1.0, 1.0)
    draw_text(15, WINDOW_HEIGHT - 35, f"PLAYER LIFE : {player_lives} / {MAX_LIVES}")
    draw_text(15, WINDOW_HEIGHT - 60, f"GAME SCORE  : {score:04d}")
    draw_text(15, WINDOW_HEIGHT - 85, f"MISSED SHOTS: {missed} / {MAX_MISSED}")

    # top right mode indicator
    view_label = "FIRST PERSON MODE" if first_person else "THIRD PERSON MODE"
    glColor3f(0.3, 0.8, 1.0)
    draw_text(WINDOW_WIDTH - 240, WINDOW_HEIGHT - 35, view_label)

    # bottom right cheat indicators
    if cheat_mode:
        glColor3f(1.0, 0.2, 0.2)
        draw_text(WINDOW_WIDTH - 220, 50, "CHEAT MODE: ON")
    if cheat_mode and cheat_vision and first_person:
        glColor3f(0.2, 0.8, 1.0)
        draw_text(WINDOW_WIDTH - 220, 25, "CHEAT VISION: ON")

    # center game over screen
    if game_over:
        glColor3f(1.0, 0.05, 0.05)
        draw_text(WINDOW_WIDTH // 2 - 80, WINDOW_HEIGHT // 2 + 20, "GAME OVER", font=GLUT_BITMAP_TIMES_ROMAN_24, bold=True)
        glColor3f(0.0, 0.0, 0.0)
        draw_text(WINDOW_WIDTH // 2 - 105, WINDOW_HEIGHT // 2 - 15, "Press 'R' to Restart", font=GLUT_BITMAP_HELVETICA_18, bold=True)

    glutSwapBuffers()


# main function
def main():
    reset_game()

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 50)
    glutCreateWindow(b"Assignment 03")

    glutReshapeFunc(reshape)
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)
    glutIdleFunc(animate)

    glutMainLoop()


if __name__ == "__main__":
    main()

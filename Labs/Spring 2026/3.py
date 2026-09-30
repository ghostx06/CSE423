from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

#  CONSTANTS
WINDOW_W        = 1000
WINDOW_H        = 800
GRID_LENGTH     = 600
CELL_SIZE       = 60
MOVE_STEP       = 10
ROT_STEP        = 5
CHEAT_ROT_STEP  = 3
BULLET_SPEED    = 15
ENEMY_SPEED     = 0.1
NUM_ENEMIES     = 5
MAX_MISSED      = 10
MAX_LIVES       = 5
BULLET_SIZE     = 10
ENEMY_HIT_R     = 55
PLAYER_HIT_R    = 70
PULSE_SPEED     = 0.05
CHEAT_FIRE_RATE = 5

#  GAME STATE
player_x            = 0.0
player_y            = 0.0
player_angle        = 0.0
player_lives        = MAX_LIVES
score               = 0
missed              = 0
game_over           = False
lying_down          = False
bullets             = []
enemies             = []
cheat_mode          = False
cheat_vision        = False
cheat_fire_cooldown = 0
camera_angle_h      = 0.0
camera_height       = 500.0
camera_dist         = 700.0
first_person        = False
fovY                = 80

#  HELPERS
def random_spawn():
    while True:
        x = random.uniform(-GRID_LENGTH + 40, GRID_LENGTH - 40)
        y = random.uniform(-GRID_LENGTH + 40, GRID_LENGTH - 40)
        if math.hypot(x - player_x, y - player_y) > 200:
            return [x, y, random.uniform(0, math.pi * 2)]

def init_enemies():
    global enemies
    enemies = [random_spawn() for _ in range(NUM_ENEMIES)]

def reset_game():
    global player_x, player_y, player_angle, player_lives, score, missed
    global game_over, lying_down, bullets, cheat_mode, cheat_vision
    global first_person, cheat_fire_cooldown, camera_angle_h, camera_height
    player_x            = 0.0
    player_y            = 0.0
    player_angle        = 0.0
    player_lives        = MAX_LIVES
    score               = 0
    missed              = 0
    game_over           = False
    lying_down          = False
    bullets             = []
    cheat_mode          = False
    cheat_vision        = False
    cheat_fire_cooldown = 0
    first_person        = False
    camera_angle_h      = 0.0
    camera_height       = 500.0
    init_enemies()

def is_in_bounds(x, y, margin=20):
    return (-GRID_LENGTH + margin < x < GRID_LENGTH - margin and
            -GRID_LENGTH + margin < y < GRID_LENGTH - margin)

def fire_bullet():
    if game_over:
        return
    rad = math.radians(player_angle)
    dx  = -math.sin(rad) * BULLET_SPEED
    dy  =  math.cos(rad) * BULLET_SPEED
    bullets.append([player_x, player_y, dx, dy])

#  WINDOW RESIZE HANDLING

def reshape(width, height):
    global WINDOW_W, WINDOW_H
    if height == 0:
        height = 1
    WINDOW_W = width
    WINDOW_H = height
    glViewport(0, 0, width, height)

#  HUD TEXT
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glDisable(GL_DEPTH_TEST) # Disable depth so text draws over 3D objects
    
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_W, 0, WINDOW_H) # Dynamically scales with reshape

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glColor3f(1.0, 0.85, 0.95)   # pookie blush-white
    glRasterPos2f(x, y)
    
    # Standard Python ord(), no ctypes needed
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    
    glEnable(GL_DEPTH_TEST) # Re-enable depth testing

# 
#  CAMERA
# 
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, WINDOW_W / WINDOW_H, 0.1, 3000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        rad = math.radians(player_angle)
        ex  = player_x + math.sin(rad) * 80
        ey  = player_y - math.cos(rad) * 80
        ez  = 130.0
        lx  = player_x - math.sin(rad) * 300
        ly  = player_y + math.cos(rad) * 300
        lz  = 20.0
        gluLookAt(ex, ey, ez, lx, ly, lz, 0, 0, 1)
    else:
        rad = math.radians(camera_angle_h)
        cx  =  math.sin(rad) * camera_dist
        cy  = -math.cos(rad) * camera_dist
        cz  =  camera_height
        gluLookAt(cx, cy, cz, player_x, player_y, 0, 0, 0, 1)

#  GRID + WALLS
def draw_grid():
    cols = int(GRID_LENGTH * 2 / CELL_SIZE)
    half = GRID_LENGTH
    glBegin(GL_QUADS)
    for i in range(cols):
        for j in range(cols):
            x0 = -half + i * CELL_SIZE
            y0 = -half + j * CELL_SIZE
            x1 = x0 + CELL_SIZE
            y1 = y0 + CELL_SIZE
            if (i + j) % 2 == 0:
                glColor3f(0.55, 0.25, 0.60)   # deep violet tile
            else:
                glColor3f(0.75, 0.45, 0.85)   # lavender tile
            glVertex3f(x0, y0, 0)
            glVertex3f(x1, y0, 0)
            glVertex3f(x1, y1, 0)
            glVertex3f(x0, y1, 0)
    glEnd()

    # Four boundary walls — hot pink
    wall_h = 80
    wall_t = 8
    glColor3f(1.0, 0.08, 0.58)
    walls = [
        (0,            GRID_LENGTH,  GRID_LENGTH * 2, wall_t        ),
        (0,           -GRID_LENGTH,  GRID_LENGTH * 2, wall_t        ),
        ( GRID_LENGTH, 0,            wall_t,          GRID_LENGTH * 2),
        (-GRID_LENGTH, 0,            wall_t,          GRID_LENGTH * 2),
    ]
    for tx, ty, sx, sy in walls:
        glPushMatrix()
        glTranslatef(tx, ty, wall_h / 2)
        glScalef(sx, sy, wall_h)
        glutSolidCube(1)
        glPopMatrix()

#  PLAYER
def draw_player():
    glPushMatrix()
    glTranslatef(player_x, player_y, 0)

    if lying_down:
        glRotatef(player_angle, 0, 0, 1)
        glRotatef(90, 1, 0, 0)
    else:
        glRotatef(player_angle, 0, 0, 1)

    # --- Legs: tapered cylinders pointing down — hot pink ---
    glColor3f(1.0, 0.08, 0.58)

    glPushMatrix()                          # left leg
    glTranslatef(-10, 0, 0)
    glRotatef(180, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 10, 3, 35, 10, 5)
    glPopMatrix()

    glPushMatrix()                          # right leg
    glTranslatef(10, 0, 0)
    glRotatef(180, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 10, 3, 35, 10, 5)
    glPopMatrix()

    # --- Body cuboid — bubblegum pink ---
    glColor3f(1.0, 0.43, 0.70)
    glPushMatrix()
    glTranslatef(0, 0, 55)
    glScalef(40, 20, 50)
    glutSolidCube(1)
    glPopMatrix()

    # --- Arms: cylinders on sides — soft pink ---
    glColor3f(1.0, 0.71, 0.76)

    glPushMatrix()                          # left arm
    glTranslatef(-28, 0, 52)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 6, 4, 22, 10, 5)
    glPopMatrix()

    glPushMatrix()                          # right arm
    glTranslatef(6, 0, 52)
    glRotatef(-90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 6, 4, 22, 10, 5)
    glPopMatrix()

    # --- Head sphere — blush white ---
    glColor3f(1.0, 0.92, 0.96)
    glPushMatrix()
    glTranslatef(0, 0, 95)
    gluSphere(gluNewQuadric(), 15, 16, 16)
    glPopMatrix()

    # --- Gun barrel: tapered cylinder pointing forward — deep violet ---
    glColor3f(0.54, 0.17, 0.89)
    glPushMatrix()
    glTranslatef(0, 10, 65)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 8, 2, 70, 10, 5)
    glPopMatrix()

    glPopMatrix()

#  ENEMIES
def draw_enemy(ex, ey, phase):
    pulse = 1.0 + 0.2 * math.sin(phase)
    glPushMatrix()
    glTranslatef(ex, ey, 0)

    # Body sphere — hot pink
    glColor3f(1.0, 0.08, 0.58)
    glPushMatrix()
    glTranslatef(0, 0, 30 * pulse)
    gluSphere(gluNewQuadric(), 30 * pulse, 16, 16)
    glPopMatrix()

    # Head sphere — blush white
    glColor3f(1.0, 0.92, 0.96)
    glPushMatrix()
    glTranslatef(0, 0, 75 * pulse)
    gluSphere(gluNewQuadric(), 20 * pulse, 16, 16)
    glPopMatrix()

    glPopMatrix()

#  BULLETS
def draw_bullets():
    glColor3f(1.0, 0.84, 0.0)
    for b in bullets:
        glPushMatrix()
        glTranslatef(b[0], b[1], 20)
        glutSolidCube(BULLET_SIZE)
        glPopMatrix()

#  UPDATE
def update():
    global bullets, enemies, score, missed, game_over, lying_down
    global player_lives, player_angle, cheat_fire_cooldown

    if game_over:
        return

    # Cheat mode: rotate continuously, fire when aligned
    if cheat_mode:
        player_angle = (player_angle + CHEAT_ROT_STEP) % 360

        if cheat_fire_cooldown > 0:
            cheat_fire_cooldown -= 1
        else:
            rad = math.radians(player_angle)
            gx  = -math.sin(rad)
            gy  =  math.cos(rad)
            for e in enemies:
                edx  = e[0] - player_x
                edy  = e[1] - player_y
                dist = math.hypot(edx, edy)
                if dist < 1:
                    continue
                edx /= dist
                edy /= dist
                dot = gx * edx + gy * edy
                if dot > math.cos(math.radians(5)):
                    fire_bullet()
                    cheat_fire_cooldown = CHEAT_FIRE_RATE
                    break

    # Move bullets
    new_bullets = []
    for b in bullets:
        b[0] += b[2]
        b[1] += b[3]
        if is_in_bounds(b[0], b[1]):
            new_bullets.append(b)
        else:
            missed += 1
            if missed >= MAX_MISSED:
                game_over  = True
                lying_down = True
    bullets = new_bullets

    if game_over:
        return

    # Move enemies toward player
    for e in enemies:
        edx  = player_x - e[0]
        edy  = player_y - e[1]
        dist = math.hypot(edx, edy)
        if dist > 1:
            e[0] += (edx / dist) * ENEMY_SPEED
            e[1] += (edy / dist) * ENEMY_SPEED
        e[2] += PULSE_SPEED

    # Bullet-enemy collision
    surviving = []
    for b in bullets:
        hit = False
        for i, e in enumerate(enemies):
            if math.hypot(b[0] - e[0], b[1] - e[1]) < ENEMY_HIT_R:
                score      += 10
                enemies[i]  = random_spawn()
                hit         = True
                break
        if not hit:
            surviving.append(b)
    bullets = surviving

    # Enemy-player collision
    for i, e in enumerate(enemies):
        if math.hypot(e[0] - player_x, e[1] - player_y) < PLAYER_HIT_R:
            if player_lives > 0:
                player_lives -= 1
            enemies[i] = random_spawn()
            if player_lives <= 0:
                game_over  = True
                lying_down = True

#  KEYBOARD
def keyboardListener(key, x, y):
    global player_x, player_y, player_angle
    global cheat_mode, cheat_vision, game_over, first_person
    global cheat_fire_cooldown

    if key == b'r':
        reset_game()
        glutPostRedisplay()
        return

    if game_over:
        return

    if key == b'w':
        rad = math.radians(player_angle)
        nx  = player_x - math.sin(rad) * MOVE_STEP
        ny  = player_y + math.cos(rad) * MOVE_STEP
        if is_in_bounds(nx, ny):
            player_x, player_y = nx, ny

    elif key == b's':
        rad = math.radians(player_angle)
        nx  = player_x + math.sin(rad) * MOVE_STEP
        ny  = player_y - math.cos(rad) * MOVE_STEP
        if is_in_bounds(nx, ny):
            player_x, player_y = nx, ny

    elif key == b'a':
        if not cheat_mode:
            player_angle = (player_angle + ROT_STEP) % 360

    elif key == b'd':
        if not cheat_mode:
            player_angle = (player_angle - ROT_STEP) % 360

    elif key == b'c':
        cheat_mode = not cheat_mode
        cheat_fire_cooldown = 0

    elif key == b'v':
        if cheat_mode and first_person:
            cheat_vision = not cheat_vision

    elif key == b'f':
        first_person = not first_person

    elif key == b' ':
        fire_bullet()

    glutPostRedisplay()

#  SPECIAL KEYS
def specialKeyListener(key, x, y):
    global camera_angle_h, camera_height

    if key == GLUT_KEY_UP:
        camera_height = min(camera_height + 20, 1200)
    elif key == GLUT_KEY_DOWN:
        camera_height = max(camera_height - 20, 80)
    elif key == GLUT_KEY_LEFT:
        camera_angle_h = (camera_angle_h - 3) % 360
    elif key == GLUT_KEY_RIGHT:
        camera_angle_h = (camera_angle_h + 3) % 360

    glutPostRedisplay() 
#  MOUSE
def mouseListener(button, state, x, y):
    global first_person
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        fire_bullet()
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person = not first_person
    glutPostRedisplay()

#  IDLE

def idle():
    update()
    glutPostRedisplay()

#  DISPLAY
def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    glEnable(GL_DEPTH_TEST) # Crucial to render 3D correctly!
    
    glLoadIdentity()

    setupCamera()

    draw_grid()
    draw_player()
    for e in enemies:
        draw_enemy(e[0], e[1], e[2])
    draw_bullets()

    # Reset modelview so HUD renders correctly on top of 3D scene
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # HUD — top left
    # Shifted slightly down so it doesn't get cut off by title bars on some OS
    draw_text(10, WINDOW_H - 40,  "Player Life Remaining: " + str(player_lives))
    draw_text(10, WINDOW_H - 65,  "Game Score: "            + str(score))
    draw_text(10, WINDOW_H - 90,  "Bullet Missed: "         + str(missed))

    # HUD — top right
    draw_text(WINDOW_W - 210, WINDOW_H - 40,
              "FIRST PERSON" if first_person else "THIRD PERSON")

    # HUD — cheat indicators bottom right
    if cheat_mode:
        draw_text(WINDOW_W - 210, 45, "CHEAT MODE ON")
    if cheat_mode and cheat_vision and first_person:
        draw_text(WINDOW_W - 210, 20, "CHEAT VISION ON")

    # Game over overlay
    if game_over:
        draw_text(WINDOW_W // 2 - 60,  WINDOW_H // 2 + 20, "GAME OVER")
        draw_text(WINDOW_W // 2 - 100, WINDOW_H // 2 - 10, "Press R to restart")

    glutSwapBuffers()

#  MAIN

def main():
    reset_game()
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(100, 50)
    glutCreateWindow(b"Bullet Frenzy | W/S:Move  A/D:Rotate  LMB:Shoot  RMB:Camera  C:Cheat  V:Vision  R:Restart")

    # Tell OpenGL to use the reshape function to dynamically track window dimensions
    glutReshapeFunc(reshape)

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()
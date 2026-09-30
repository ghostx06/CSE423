from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math

# =====================================================================
#  TASK 2 - The Amazing Box
# =====================================================================

w2, h2 = 600, 600
t2     = None
BOX    = 250

box_points    = []
speed_mult    = 1.0
BASE_SPEED    = 2.0
blinking      = False
blink_visible = True
blink_counter = 0
frozen        = False

DIAGONALS = [(1,1),(1,-1),(-1,1),(-1,-1)]


def draw_point(x, y, size=4):
    glPointSize(size)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

def draw_line(x1, y1, x2, y2):
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()


def t2_convert(mx, my):
    ox = mx - w2 / 2
    oy = h2 / 2 - my
    return ox, oy


def t2_update(value):
    global blink_counter, blink_visible

    if not frozen:
        spd = BASE_SPEED * speed_mult
        for p in box_points:
            p[0] += p[2] * spd
            p[1] += p[3] * spd
            if p[0] >  BOX: p[0] =  BOX; p[2] = -p[2]
            if p[0] < -BOX: p[0] = -BOX; p[2] = -p[2]
            if p[1] >  BOX: p[1] =  BOX; p[3] = -p[3]
            if p[1] < -BOX: p[1] = -BOX; p[3] = -p[3]

        if blinking:
            blink_counter += 1
            if blink_counter >= 16:   # ~500ms per state
                blink_visible = not blink_visible
                blink_counter = 0

    glutPostRedisplay()
    glutTimerFunc(30, t2_update, 0)


def display():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    glViewport(0, 0, w2, h2)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-300, 300, -300, 300, 0, 1)
    glMatrixMode(GL_MODELVIEW)

    # Boundary box
    glColor3f(0.5, 0.5, 0.5)
    glLineWidth(2.0)
    draw_line(-BOX, -BOX,  BOX, -BOX)
    draw_line( BOX, -BOX,  BOX,  BOX)
    draw_line( BOX,  BOX, -BOX,  BOX)
    draw_line(-BOX,  BOX, -BOX, -BOX)
    glLineWidth(1.0)

    for p in box_points:
        px, py, dx, dy, r, g, b = p
        if blinking and not blink_visible:
            glColor3f(0.0, 0.0, 0.0)
        else:
            glColor3f(r, g, b)
        draw_point(px, py, 7)

    glutSwapBuffers()


def mouse_listener(button, state, x, y):
    global blinking, blink_visible, blink_counter
    if frozen:
        return
    if state == GLUT_DOWN:
        ox, oy = t2_convert(x, y)
        ox = max(-BOX, min(BOX, ox))
        oy = max(-BOX, min(BOX, oy))
        if button == GLUT_RIGHT_BUTTON:
            dx, dy = random.choice(DIAGONALS)
            r, g, b = random.random(), random.random(), random.random()
            box_points.append([ox, oy, float(dx), float(dy), r, g, b])
        elif button == GLUT_LEFT_BUTTON:
            blinking = not blinking
            if blinking:
                blink_visible = True
                blink_counter = 0


def keyboard_listener(key, x, y):
    global frozen
    if key == b' ':
        frozen = not frozen


def special_key_listener(key, x, y):
    global speed_mult
    if frozen:
        return
    if key == GLUT_KEY_UP:
        speed_mult = min(speed_mult + 0.5, 10.0)
    elif key == GLUT_KEY_DOWN:
        speed_mult = max(speed_mult - 0.5, 0.1)


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(w2, h2)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Task 2: Amazing Box")
    glutDisplayFunc(display)
    glutMouseFunc(mouse_listener)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutTimerFunc(30, t2_update, 0)

    

    glutMainLoop()


if __name__ == "__main__":
    main()
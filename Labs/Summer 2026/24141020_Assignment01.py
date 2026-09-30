#task 1

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

# variables
WINDOW_WIDTH = 500 
WINDOW_HEIGHT = 500
brightness = 0.0
rain_bend = 0.0

# rain setup
rain_drops = []
for i in range(150):
    rain_drops.append({
        'x':random.randint(-300, 300),
        'y':random.randint(-300, 300),
        'speed': random.randint(2,5)
    })


def convert_coordinate(x, y):
    a = x - (WINDOW_WIDTH / 2)
    b = (WINDOW_HEIGHT / 2) - y
    return a, b

# drawing functions
def draw_triangle(x1, y1, x2, y2, x3, y3, r, g, b):
    glColor3f(r, g, b)
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glEnd()

def draw_rectangle(x1, y1, x2, y2, r, g, b):
    glColor3f(r, g, b)
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)
    glEnd()

def draw_line(x1, y1, x2, y2, r, g, b, width=1):
    glLineWidth(width)
    glColor3f(r, g, b)
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()

def draw_point(x, y, r, g, b, size=1):
    glPointSize(size)
    glColor3f(r, g, b)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

def draw_background():
    sky_r = brightness
    sky_g = brightness
    sky_b = brightness

    ground_r = 0.33
    ground_g = 0.27
    ground_b = 0.07

    # sky
    draw_rectangle(-250, 0, 250, 250, sky_r, sky_g, sky_b)
    # ground
    draw_rectangle(-250, -250, 250, 0, ground_r, ground_g, ground_b)

def draw_trees():
    # tree
    for i in range(-270, 280, 30):
        draw_triangle(i - 20, 0, i + 20, 0, i, 45, 0.0, 0.8, 0.0)

def draw_house():
    # house body
    draw_rectangle(-120, -100, 120, 10, 1.0, 1.0, 1.0)

    # house roof
    draw_triangle(-135, 10, 135, 10, 0, 75, 0.1, 0.1, 0.85)

    # house door
    draw_rectangle(-18, -100, 18, -10, 0.0, 0.55, 0.95)
    draw_rectangle(-18, -100, -18, -10, 0.0, 0.55, 0.95)
    draw_line(-18, -100, -18, -10, 0.0, 0.0, 0.0, 2)
    draw_line(-18, -10, 18, -10, 0.0, 0.0, 0.0, 2)
    draw_line(18, -10, 18, -100, 0.0, 0.0, 0.0, 2)

    # knob
    draw_point(10, -55, 0.0, 0.0, 0.0, 5)
    
    # left window
    draw_rectangle(-75, -40, -35, 0, 0.0, 0.55, 0.95)
    draw_line(-75, -40, -35, -40, 0.0, 0.0, 0.0, 2)
    draw_line(-35, -40, -35, 0, 0.0, 0.0, 0.0, 2)
    draw_line(-35, 0, -75, 0, 0.0, 0.0, 0.0, 2)
    draw_line(-75, 0, -75, -40, 0.0, 0.0, 0.0, 2)
    draw_line(-55, -40, -55, 0, 0.0, 0.0, 0.0, 2)
    draw_line(-75, -20, -35, -20, 0.0, 0.0, 0.0, 2)

    # right window
    draw_rectangle(35, -40, 75, 0, 0.0, 0.55, 0.95)
    draw_line(35, -40, 75, -40, 0.0, 0.0, 0.0, 2)
    draw_line(75, -40, 75, 0, 0.0, 0.0, 0.0, 2)
    draw_line(75, 0, 35, 0, 0.0, 0.0, 0.0, 2)
    draw_line(35, 0, 35, -40, 0.0, 0.0, 0.0, 2)
    draw_line(55, -40, 55, 0, 0.0, 0.0, 0.0, 2)
    draw_line(35, -20, 75, -20, 0.0, 0.0, 0.0, 2)

def draw_rain():
    # drawing rain
    r = 0.0
    g = 0.6
    b = 0.8
    for drops in rain_drops:
        draw_line(
            drops['x'], drops['y'],
            drops['x'] + rain_bend, drops['y'] - 10,
            r,g,b, 2
        )


def animate():
    global rain_bend
    for drops in rain_drops:
        drops['y'] -= drops['speed']
        drops['x'] += rain_bend

        # reset drops to the top
        if drops['y'] <  -260:
            drops['y'] = random.randint(250, 300)
            drops['x'] = random.randint(-300, 300)
    
    glutPostRedisplay()


def keyboard_listener(key, x, y):
    global brightness
    if key == b'd':
        brightness += 0.1
        brightness = min(1.0, brightness)
        print(f"Brightness increased. Updated value = {brightness}")
    elif key == b'a':
        brightness-= 0.1
        brightness = max(0.0, brightness)
        print(f"Brightness decreased. Updated value = {brightness}")
    glutPostRedisplay()


def special_key_listener(key, x, y):
    global rain_bend
    if key == GLUT_KEY_LEFT:
        rain_bend = max(-3.0, rain_bend - 0.5)
        print(f"Rain bended leftwards")
    elif key == GLUT_KEY_RIGHT:
        rain_bend = min(3.0, rain_bend + 0.5)
        print(f"Rain bended rightwards")
    glutPostRedisplay()

def setup_projection():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-250, 250, -250, 250, 0, 1)
    glMatrixMode(GL_MODELVIEW)

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    draw_background()
    draw_trees()
    draw_house()
    draw_rain()
    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Task 01")
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMainLoop()

if __name__ == "__main__":
    main()


#task 2
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

WINDOW_WIDTH = 500
WINDOW_HEIGHT = 500

points = []               
speed_multiplier = 0.1    
frozen = False            
blinking = False          

BOX_MIN, BOX_MAX = -250, 250


def convert_coordinate(x, y):
    a = x - (WINDOW_WIDTH / 2)
    b = (WINDOW_HEIGHT / 2) - y
    return a, b

def draw_line(x1, y1, x2, y2, r, g, b, width=1):
    glLineWidth(width)
    glColor3f(r, g, b)
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()


def draw_point(x, y, r, g, b, size=6):
    glPointSize(size)
    glColor3f(r, g, b)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

def draw_points():
    for point in points:
        draw_point(point['x'], point['y'], point['r'], point['g'], point['b'], 6)


def keyboard_listener(key, x, y):
    global frozen
    if key == b' ':
        if frozen == True:
            frozen = False
        else:
            frozen = True
    glutPostRedisplay()

def special_key_listener(key, x, y):
    global speed_multiplier
    if frozen == False:
        if key == GLUT_KEY_UP:
            speed_multiplier = min(2.5, speed_multiplier + 0.05)
            print(f"Speed increased.")
        elif key == GLUT_KEY_DOWN:
            speed_multiplier = max(0.05, speed_multiplier - 0.05)
            print(f"Speed decreased.")
    glutPostRedisplay()

def mouse_listener(button, state, x, y):
    if frozen == False:
        ball_x, ball_y = convert_coordinate(x, y)
        # left click blinking
        if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
            global blinking
            if blinking == True:
                blinking = False
            else:
                blinking = True
            
        # right click spawn
        elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
            base_speed = 0.1
            dx = random.choice([-base_speed, base_speed])
            dy = random.choice([-base_speed, base_speed])
            
            points.append({
                'x': ball_x,
                'y': ball_y,
                'dx': dx,
                'dy': dy,
                'r': random.random(),
                'g': random.random(),
                'b': random.random()
            })
            print("Spawned point at", ball_x, ball_y)
            
    glutPostRedisplay()

def animate():
    global speed_multiplier
    if frozen == False:
        for point in points:
            point['x'] = point['x'] + (point['dx'] * speed_multiplier)
            point['y'] = point['y'] + (point['dy'] * speed_multiplier)
            
            if point['x'] < BOX_MIN or point['x'] > BOX_MAX:
                point['dx'] = -point['dx']
                
            if point['y'] < BOX_MIN or point['y'] > BOX_MAX:
                point['dy'] = -point['dy']
                
        glutPostRedisplay()


def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    setup_projection()
    
    if blinking == True and int(time.time() * 2) % 2 == 0:
        pass
    else:
        draw_points()
        
    glutSwapBuffers()


def setup_projection():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-250, 250, -250, 250, 0, 1)
    glMatrixMode(GL_MODELVIEW)


def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Task 02")
    glutDisplayFunc(display)
    glutIdleFunc(animate)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(special_key_listener)
    glutMouseFunc(mouse_listener)
    glutMainLoop()

if __name__ == "__main__":
    main()
